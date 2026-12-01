import { clearSessionCookie, getAuthUser, json } from "./_auth.js";

export async function onRequestPost() {
  return json({ ok: true }, 200, { "Set-Cookie": clearSessionCookie() });
}

export async function onRequestGet({ request, env }) {
  const user = await getAuthUser(request, env);
  return json({ user });
}
