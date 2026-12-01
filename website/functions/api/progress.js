import { getAuthUser, json } from "./_auth.js";

async function loadProgressMap(db, userId) {
  const { results } = await db
    .prepare("SELECT item_key FROM progress WHERE user_id = ? AND done = 1")
    .bind(userId)
    .all();
  const map = {};
  for (const row of results || []) map[row.item_key] = 1;
  return map;
}

export async function onRequestGet({ request, env }) {
  const user = await getAuthUser(request, env);
  if (!user) return json({ error: "未登录" }, 401);
  const progress = await loadProgressMap(env.DB, user.id);
  return json({ progress });
}

export async function onRequestPut({ request, env }) {
  const user = await getAuthUser(request, env);
  if (!user) return json({ error: "未登录" }, 401);

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "请求格式错误" }, 400);
  }

  const now = Math.floor(Date.now() / 1000);

  if (body.reset === true) {
    await env.DB.prepare("DELETE FROM progress WHERE user_id = ?")
      .bind(user.id)
      .run();
    return json({ progress: {} });
  }

  if (Array.isArray(body.keys)) {
    const cleanKeys = body.keys
      .map((k) => String(k || "").trim())
      .filter((k) => k.length > 0 && k.length <= 200);
    if (cleanKeys.length > 0) {
      const stmt = env.DB.prepare(
        "INSERT OR REPLACE INTO progress (user_id, item_key, done, updated_at) VALUES (?, ?, 1, ?)"
      );
      await env.DB.batch(cleanKeys.map((k) => stmt.bind(user.id, k, now)));
    }
    const progress = await loadProgressMap(env.DB, user.id);
    return json({ progress });
  }

  const itemKey = String(body.item_key || "").trim();
  if (!itemKey || itemKey.length > 200) {
    return json({ error: "无效的课件标识" }, 400);
  }

  if (body.done) {
    await env.DB.prepare(
      "INSERT OR REPLACE INTO progress (user_id, item_key, done, updated_at) VALUES (?, ?, 1, ?)"
    )
      .bind(user.id, itemKey, now)
      .run();
  } else {
    await env.DB.prepare(
      "DELETE FROM progress WHERE user_id = ? AND item_key = ?"
    )
      .bind(user.id, itemKey)
      .run();
  }

  const progress = await loadProgressMap(env.DB, user.id);
  return json({ progress });
}
