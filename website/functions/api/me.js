import { getAuthUser, json } from "./_auth.js";

export async function onRequestGet({ request, env }) {
  const user = await getAuthUser(request, env);
  return json({ user });
}
