"""Encrypt a self-contained HTML page behind a passphrase.

Usage: python3 encrypt_page.py SOURCE.html OUTPUT.html
The passphrase is read from the PAGE_PASS environment variable.
AES-256-GCM, key derived with PBKDF2-SHA256.
"""
import base64, os, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 2000000
src, out = sys.argv[1], sys.argv[2]
pw = os.environ['PAGE_PASS'].strip().encode()
data = open(src, 'rb').read()
salt, iv = os.urandom(16), os.urandom(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(pw)
ct = AESGCM(key).encrypt(iv, data, None)
b = lambda x: base64.b64encode(x).decode()

page = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="theme-color" content="#12343b">
<title>療程規劃</title>
<style>
  body {{ margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center; background: #12343b; font-family: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", sans-serif; }}
  form {{ background: #fff; border-radius: 8px; padding: 24px 22px; width: min(86vw, 340px); box-sizing: border-box; }}
  h1 {{ font-size: 1.15rem; margin: 0 0 14px; color: #12343b; }}
  input {{ width: 100%; box-sizing: border-box; font-size: 16px; padding: 10px; border: 1px solid #b9d0d1; border-radius: 5px; }}
  button {{ width: 100%; margin-top: 10px; font-size: 16px; padding: 10px; border: 0; border-radius: 5px; background: #2f6f73; color: #fff; font-weight: 700; }}
  label {{ display: flex; gap: 6px; align-items: center; margin-top: 10px; font-size: .9rem; color: #3d555c; }}
  label input {{ width: auto; }}
  #msg {{ min-height: 1.4em; margin: 10px 0 0; font-size: .9rem; color: #9a3a26; }}
</style></head><body>
<form id="f" autocomplete="off">
  <h1>請輸入密碼</h1>
  <input id="p" type="password" autocapitalize="none" autocorrect="off" spellcheck="false" autofocus>
  <label><input id="k" type="checkbox" checked> 在這台裝置記住</label>
  <button type="submit">開啟</button>
  <p id="msg"></p>
</form>
<script>
(function () {{
  var S = "{b(salt)}", IV = "{b(iv)}", N = {ITER}, KEY = "plan-key-v1";
  var CT = "{b(ct)}";
  function u8(s) {{ var r = atob(s), a = new Uint8Array(r.length); for (var i = 0; i < r.length; i++) a[i] = r.charCodeAt(i); return a; }}
  function b64(buf) {{ var a = new Uint8Array(buf), s = ""; for (var i = 0; i < a.length; i++) s += String.fromCharCode(a[i]); return btoa(s); }}
  var msg = document.getElementById("msg");
  function open_(raw) {{
    return crypto.subtle.importKey("raw", raw, "AES-GCM", false, ["decrypt"]).then(function (k) {{
      return crypto.subtle.decrypt({{ name: "AES-GCM", iv: u8(IV) }}, k, u8(CT));
    }}).then(function (pt) {{
      var html = new TextDecoder().decode(pt);
      document.open(); document.write(html); document.close();
    }});
  }}
  function derive(pw) {{
    return crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveBits"]).then(function (k) {{
      return crypto.subtle.deriveBits({{ name: "PBKDF2", salt: u8(S), iterations: N, hash: "SHA-256" }}, k, 256);
    }});
  }}
  if (!window.crypto || !crypto.subtle) {{ msg.textContent = "這個瀏覽器無法解密，請改用 Safari 或 Chrome 以 https 網址開啟。"; return; }}
  var saved = null;
  try {{ saved = localStorage.getItem(KEY); }} catch (e) {{}}
  if (saved) open_(u8(saved)).catch(function () {{ try {{ localStorage.removeItem(KEY); }} catch (e) {{}} }});
  document.getElementById("f").addEventListener("submit", function (ev) {{
    ev.preventDefault();
    msg.style.color = "#3d555c"; msg.textContent = "解密中…";
    var keep = document.getElementById("k").checked;
    derive(document.getElementById("p").value.trim()).then(function (bits) {{
      return open_(bits).then(function () {{ if (keep) try {{ localStorage.setItem(KEY, b64(bits)); }} catch (e) {{}} }});
    }}).catch(function () {{ msg.style.color = "#9a3a26"; msg.textContent = "密碼不正確。"; }});
  }});
}})();
</script>
</body></html>"""
open(out, 'w', encoding='utf-8').write(page)
print('ok', round(len(page) / 1024), 'KB')
