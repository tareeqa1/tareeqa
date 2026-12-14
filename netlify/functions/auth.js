// Starts GitHub login for the Decap CMS admin panel (/admin).
// Needs GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in Netlify environment variables.
const crypto = require("crypto");

exports.handler = async (event) => {
  const id = process.env.GITHUB_CLIENT_ID;
  if (!id) return { statusCode: 500, body: "GITHUB_CLIENT_ID is not set in Netlify environment variables." };
  const host = event.headers["x-forwarded-host"] || event.headers.host;
  const state = crypto.randomBytes(16).toString("hex");
  const params = new URLSearchParams({
    client_id: id,
    redirect_uri: `https://${host}/api/callback`,
    scope: "repo,user",
    state,
  });
  return {
    statusCode: 302,
    headers: {
      Location: `https://github.com/login/oauth/authorize?${params}`,
      "Set-Cookie": `decap_state=${state}; Path=/api; HttpOnly; Secure; SameSite=Lax; Max-Age=600`,
      "Cache-Control": "no-store",
    },
  };
};
