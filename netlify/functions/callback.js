// Finishes GitHub login and hands the token to the Decap CMS window.
const page = (status, content) => `<!doctype html><html><body><p>${status === "success" ? "Login ho gaya, ye window band ho rahi hai..." : "Login nahi ho saka."}</p>
<script>
(function () {
  var msg = "authorization:github:${status}:" + ${JSON.stringify(JSON.stringify(content))};
  function receive(e) {
    if (e.origin !== window.location.origin) return;
    window.opener.postMessage(msg, e.origin);
    window.removeEventListener("message", receive, false);
  }
  window.addEventListener("message", receive, false);
  window.opener && window.opener.postMessage("authorizing:github", window.location.origin);
})();
</script></body></html>`;

exports.handler = async (event) => {
  const q = event.queryStringParameters || {};
  const cookie = (event.headers.cookie || "").match(/decap_state=([a-f0-9]+)/);
  const html = (s, c) => ({ statusCode: 200, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" }, body: page(s, c) });
  if (!q.code || !q.state || !cookie || cookie[1] !== q.state) return html("error", { message: "Invalid login state. Please try again." });
  try {
    const r = await fetch("https://github.com/login/oauth/access_token", {
      method: "POST",
      headers: { Accept: "application/json", "Content-Type": "application/json" },
      body: JSON.stringify({ client_id: process.env.GITHUB_CLIENT_ID, client_secret: process.env.GITHUB_CLIENT_SECRET, code: q.code }),
    });
    const d = await r.json();
    if (!d.access_token) return html("error", { message: d.error_description || "GitHub did not return a token." });
    return html("success", { token: d.access_token, provider: "github" });
  } catch (e) {
    return html("error", { message: "Login failed: " + e.message });
  }
};
