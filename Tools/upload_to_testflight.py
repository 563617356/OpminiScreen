#!/usr/bin/env python3
"""Upload an App Store signed IPA to TestFlight via the App Store Connect
Build Upload API (API 4.1+), using only Python stdlib + openssl.

No iTMSTransporter / Transporter app required. Steps:
  1. Build an ES256 JWT from an ASC API key (.p8).
  2. Find the App by bundle id (from IPA Info.plist) via GET /v1/apps.
  3. POST /v1/buildUploads.
  4. POST /v1/buildUploadFiles -> uploadOperations.
  5. PUT each chunk to Apple's pre-signed URLs.
  6. PATCH /v1/buildUploadFiles/{id} to commit.
  7. Poll GET /v1/buildUploads/{id} until COMPLETE / FAILED.

Env vars:
  ASC_API_KEY_B64   base64 of AuthKey_<KEY_ID>.p8  (or ASC_API_KEY_PATH)
  ASC_API_KEY_ID    key ID
  ASC_API_ISSUER    issuer ID
  IPA_PATH          path to the signed .ipa
"""
import base64, hashlib, json, os, plistlib, subprocess, sys, tempfile, time, urllib.request, urllib.error, zipfile

API = 'https://api.appstoreconnect.apple.com/v1'


def b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b'=').decode()


def log(*a):
    print('[TF]', *a, flush=True)


def make_jwt(key_path: str, key_id: str, issuer: str) -> str:
    header = b64u(json.dumps({'alg': 'ES256', 'kid': key_id, 'typ': 'JWT'},
                             separators=(',', ':')).encode())
    now = int(time.time())
    payload = b64u(json.dumps({'iss': issuer, 'iat': now, 'exp': now + 1200,
                               'aud': 'appstoreconnect-v1'},
                              separators=(',', ':')).encode())
    signing_input = f'{header}.{payload}'.encode()
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(signing_input)
        msg_path = f.name
    sig_path = msg_path + '.sig'
    r = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', key_path,
                        '-out', sig_path, msg_path], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'openssl sign failed: {r.stderr}')
    sig = b64u(open(sig_path, 'rb').read())
    os.unlink(msg_path); os.unlink(sig_path)
    return f'{header}.{payload}.{sig}'


def request(token: str, method: str, url: str, body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {'Authorization': f'Bearer {token}', 'Accept': 'application/json'}
    if data is not None:
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        log(f'HTTP {e.code} {method} {url.split("/v1/")[-1]}: {raw[:500]}')
        raise


def ipa_metadata(ipa: str):
    with zipfile.ZipFile(ipa) as z:
        app = next(n for n in z.namelist()
                   if n.endswith('.app/Info.plist') and n.startswith('Payload/'))
        plist = plistlib.loads(z.read(app))
    return plist['CFBundleIdentifier'], plist['CFBundleShortVersionString'], plist['CFBundleVersion']


def main():
    ipa = os.environ.get('IPA_PATH', '')
    key_id = os.environ.get('ASC_API_KEY_ID', '')
    issuer = os.environ.get('ASC_API_ISSUER', '')
    key_b64 = os.environ.get('ASC_API_KEY_B64', '')
    key_path_env = os.environ.get('ASC_API_KEY_PATH', '')
    if not (ipa and key_id and issuer):
        raise SystemExit('IPA_PATH, ASC_API_KEY_ID, ASC_API_ISSUER are required')
    if not os.path.isfile(ipa):
        raise SystemExit(f'IPA not found: {ipa}')

    if key_path_env and os.path.isfile(key_path_env):
        key_path = key_path_env
    elif key_b64:
        key_path = os.path.join(tempfile.gettempdir(), f'AuthKey_{key_id}.p8')
        open(key_path, 'wb').write(base64.b64decode(key_b64))
        os.chmod(key_path, 0o600)
    else:
        raise SystemExit('ASC_API_KEY_B64 or ASC_API_KEY_PATH is required')

    token = make_jwt(key_path, key_id, issuer)
    bundle, version, build = ipa_metadata(ipa)
    log(f'IPA: bundle={bundle} version={version} build={build}')

    # 1. Find App id by bundle id
    _, apps = request(token, 'GET', f'{API}/apps?limit=200')
    app_id = None
    for a in apps.get('data', []):
        if a['attributes'].get('bundleId') == bundle:
            app_id = a['id']
            log(f'App found: {a["attributes"].get("name")} id={app_id}')
            break
    if not app_id:
        raise SystemExit(f'No App in ASC matches bundle id {bundle}. '
                         f'Create the App in App Store Connect first.')

    # 2. Create buildUpload
    st, resp = request(token, 'POST', f'{API}/buildUploads', {
        'data': {
            'type': 'buildUploads',
            'attributes': {
                'cfBundleShortVersionString': version,
                'cfBundleVersion': build,
                'platform': 'IOS',
            },
            'relationships': {'app': {'data': {'type': 'apps', 'id': app_id}}},
        }
    })
    upload_id = resp['data']['id']
    log(f'buildUpload created: {upload_id} ({st})')

    # 3. Reserve file -> uploadOperations
    size = os.path.getsize(ipa)
    with open(ipa, 'rb') as f:
        md5 = hashlib.md5(f.read()).hexdigest()
    st, resp = request(token, 'POST', f'{API}/buildUploadFiles', {
        'data': {
            'type': 'buildUploadFiles',
            'attributes': {
                'fileName': os.path.basename(ipa),
                'fileSize': size,
                'assetType': 'ASSET',
                'uti': 'com.apple.ipa',
            },
            'relationships': {'buildUpload': {'data': {'type': 'buildUploads', 'id': upload_id}}},
        }
    })
    file_id = resp['data']['id']
    ops = (resp['data']['attributes'].get('uploadOperations') or
           resp['data']['attributes'].get('deliveryFileUploadOperations') or [])
    log(f'buildUploadFile {file_id}: {len(ops)} upload operation(s), size={size}')

    # 4. PUT chunks exactly as instructed
    with open(ipa, 'rb') as f:
        whole = f.read()
    for i, op in enumerate(ops, 1):
        offset = int(op['offset']); length = int(op['length'])
        chunk = whole[offset:offset + length]
        hdrs = {}
        for h in op.get('requestHeaders', []):
            hdrs[h['name']] = h['value']
        req = urllib.request.Request(op['url'], data=chunk, headers=hdrs,
                                     method=op.get('method', 'PUT'))
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    log(f'  chunk {i}/{len(ops)} uploaded ({r.status}, {length} bytes)')
                    break
            except Exception as e:
                if attempt == 2:
                    raise RuntimeError(f'chunk {i} upload failed: {e}')
                time.sleep(2)

    # 5. Commit
    st, resp = request(token, 'PATCH', f'{API}/buildUploadFiles/{file_id}', {
        'data': {
            'type': 'buildUploadFiles',
            'id': file_id,
            'attributes': {
                'uploaded': True,
                'sourceFileChecksums': {
                    'file': {'hash': md5, 'algorithm': 'MD5'},
                },
            },
        }
    })
    log(f'Committed upload file ({st}). Apple is processing the build.')

    # 6. Poll state (best-effort, do not fail build on timeout)
    deadline = time.time() + 600
    while time.time() < deadline:
        time.sleep(15)
        try:
            _, s = request(token, 'GET', f'{API}/buildUploads/{upload_id}')
            state = s['data']['attributes'].get('state')
            log(f'buildUpload state: {state}')
            if str(state).upper() in ('COMPLETE', 'FAILED', 'VALID', 'PROCESSING'):
                break
        except Exception as e:
            log(f'poll warning: {e}')
    log('Upload flow finished. Check App Store Connect > TestFlight for processing status.')


if __name__ == '__main__':
    main()
