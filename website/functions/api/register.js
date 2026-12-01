import { createSessionCookie, hashPassword, json } from "./_auth.js";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export async function onRequestPost({ request, env }) {
  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "请求格式错误" }, 400);
  }

  const email = String(body.email || "").trim().toLowerCase();
  const password = String(body.password || "");
  const rawName = String(body.name || "").trim();
  const name = rawName || email.split("@")[0] || "学习者";

  if (!EMAIL_RE.test(email) || email.length > 120) {
    return json({ error: "请输入有效的邮箱地址" }, 400);
  }
  if (password.length < 6 || password.length > 128) {
    return json({ error: "密码长度需在 6 到 128 位之间" }, 400);
  }
  if (name.length > 40) {
    return json({ error: "昵称不能超过 40 个字符" }, 400);
  }

  const existing = await env.DB.prepare("SELECT id FROM users WHERE email = ?")
    .bind(email)
    .first();
  if (existing) {
    return json({ error: "该邮箱已注册，请直接登录" }, 409);
  }

  const { hash, salt } = await hashPassword(password);
  const now = Math.floor(Date.now() / 1000);
  const result = await env.DB.prepare(
    "INSERT INTO users (email, name, password_hash, password_salt, created_at) VALUES (?, ?, ?, ?, ?)"
  )
    .bind(email, name, hash, salt, now)
    .run();

  const user = { id: result.meta.last_row_id, email, name };
  const cookie = await createSessionCookie(user, env.AUTH_SECRET);
  return json({ user }, 201, { "Set-Cookie": cookie });
}
