// The question box on the Puppet Network's websites. Two callers:
//   a website     { show, name, text }               puts one question in, if it's clean and the visitor hasn't just asked
//   the studio PC { take: true } + x-show + x-show-key   collects what's waiting for that show.
// The PC makes up its own key. The first call before tpn_desks.claim_until registers it (as a hash), and from then on only that key works.
import { createClient } from "npm:@supabase/supabase-js@2";
const SECRET = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, db = createClient(Deno.env.get("SUPABASE_URL")!, SECRET), SITES = ["https://tinymana.github.io", "https://www.thepuppet.network"], SHOWS = ["desire"];
const hash = async (s: string, n = 32) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(SECRET + "|" + s)))].slice(0, n).map((b) => b.toString(16).padStart(2, "0")).join("");
const LINK = /https?:|www\.|\S+@\S+\.\w|(?:\+?\d[\s().-]*){7,}/i, ago = (m: number) => new Date(Date.now() - m * 60e3).toISOString();
const clear = async () => { await db.from("tpn_questions").delete().lt("created_at", ago(7 * 1440)); await db.from("tpn_questions").delete().lt("taken_at", ago(30)); };   // gone half an hour after the studio has them, or after a week
Deno.serve(async (req) => {
  const origin = req.headers.get("origin") ?? "", cors = { "access-control-allow-origin": SITES.includes(origin) ? origin : SITES[0], "access-control-allow-headers": "content-type", vary: "origin" };
  const say = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { ...cors, "content-type": "application/json" } });
  if (req.method === "OPTIONS") return new Response(null, { headers: cors });
  if (req.method !== "POST") return say(405, { error: "post only" });
  let d: Record<string, unknown>; try { d = JSON.parse((await req.text()).slice(0, 2000)); if (!d || typeof d !== "object") throw 0; } catch { return say(400, { error: "That didn't arrive in one piece. Try again." }); }
  if (d.take) {
    const show = req.headers.get("x-show") ?? "", key = req.headers.get("x-show-key") ?? "";
    if (!SHOWS.includes(show) || !/^[\w-]{40,100}$/.test(key)) return say(403, { error: "no" });
    const mine = await hash("desk|" + key), now = new Date().toISOString(), { data: desk } = await db.from("tpn_desks").select("key_hash").eq("show", show).maybeSingle();
    if (!desk) return say(403, { error: "no" });
    if (!desk.key_hash) { const { data: won } = await db.from("tpn_desks").update({ key_hash: mine, claimed_at: now, seen_at: now }).eq("show", show).is("key_hash", null).gt("claim_until", now).select("show"); if (!won?.length) return say(403, { error: "no" }); }
    else if (desk.key_hash !== mine) return say(403, { error: "no" });
    else await db.from("tpn_desks").update({ seen_at: now }).eq("show", show);
    await clear();
    const { data, error } = await db.from("tpn_questions").update({ taken_at: now }).eq("show", show).is("taken_at", null).select("who,name,body"); if (error) return say(500, { error: "try again" });
    return say(200, { questions: (data ?? []).map((q) => ({ who: q.who, name: q.name, text: q.body })) });
  }
  if (!SITES.includes(origin)) return say(403, { error: "no" });
  const show = String(d.show ?? ""); if (!SHOWS.includes(show)) return say(400, { error: "That show isn't taking questions." });
  const name = String(d.name ?? "").replace(/\s+/g, " ").trim().slice(0, 40), body = String(d.text ?? "").replace(/\s+/g, " ").trim().slice(0, 220);
  if (body.length < 3) return say(400, { error: "That needs a bit more to go on." });
  if (LINK.test(body + " " + name)) return say(400, { error: "Please leave out links, numbers and addresses." });
  const who = await hash("who|" + (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim(), 12);
  const { data: desk } = await db.from("tpn_desks").select("claimed_at").eq("show", show).maybeSingle(); if (!desk?.claimed_at) return say(503, { error: "The mailbox isn’t open yet. Try again soon." });   // nobody should write to an empty studio
  await clear();
  const count = () => db.from("tpn_questions").select("id", { count: "exact", head: true });
  const [mine, all] = await Promise.all([count().eq("who", who).gt("created_at", ago(20)), count().eq("show", show).is("taken_at", null)]);
  if ((mine.count ?? 0) > 0) return say(429, { error: "That one’s in. Give it twenty minutes before the next." });
  if ((all.count ?? 0) >= 40) return say(429, { error: "The mailbox is full right now. Try again after her next show." });
  const { error } = await db.from("tpn_questions").insert({ show, who, name, body }); return error ? say(500, { error: "The line dropped. Try again." }) : say(200, { ok: true });
});
