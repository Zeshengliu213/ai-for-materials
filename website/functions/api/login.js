import { createSessionCookie, json, verifyPassword } from "./_auth.js";

export async function onRequestPost({ request, env }) {
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "请求格式错误" }, 400);
  }

  const email = String(body.email || "").trim().toLowerCase();
  const password = String(body.password || "");
  if (!email || !password) {
    return json({ error: "请输入邮箱和密码" }, 400);
  }

  const row = await env.DB.prepare(
    "SELECT id, email, name, password_hash, password_salt FROM users WHERE email = ?"
  )
    .bind(email)
    .first();

  if (!row || !(await verifyPassword(password, row.password_hash, row.password_salt))) {
    return json({ error: "邮箱或密码错误" }, 401);
  }

  const user = { id: row.id, email: row.email, name: row.name };
  const cookie = await createSessionCookie(user, env.AUTH_SECRET);
  return json({ user }, 200, { "Set-Cookie": cookie });
}
