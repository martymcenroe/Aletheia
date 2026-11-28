/* global URL, Headers, Response, fetch */
// Aletheia site CloudFlare Worker
// Serves aletheia.thrivetech.ai by passing requests through to GitHub Pages,
// which builds the site from main:/docs on every push.
//
// Issue #961: aletheia.study lapsed; a Worker custom domain needs no DNS edit.

const ORIGIN = "https://martymcenroe.github.io/Aletheia";

export default {
  async fetch(request) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", { status: 405, headers: { Allow: "GET, HEAD" } });
    }

    const url = new URL(request.url);
    const upstream = await fetch(ORIGIN + url.pathname + url.search, {
      method: request.method,
      redirect: "manual",
    });

    // Pages redirects /dir to /dir/ on its own host; keep the visitor on ours.
    const location = upstream.headers.get("Location");
    if (location && location.startsWith(ORIGIN)) {
      const headers = new Headers(upstream.headers);
      headers.set("Location", url.origin + location.slice(ORIGIN.length));
      return new Response(upstream.body, { status: upstream.status, headers });
    }

    return upstream;
  }
};
