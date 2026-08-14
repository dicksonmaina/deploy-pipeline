export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // Redirect old paths at the edge (no origin hit needed)
    if (url.pathname === "/old-page") {
      return Response.redirect(url.origin + "/new-page", 301);
    }

    // Add geo headers from the edge
    const country = request.headers.get("cf-ipcountry") || "unknown";
    const response = await fetch(request);
    const newResponse = new Response(response.body, response);
    newResponse.headers.set("x-served-region", country);
    return newResponse;
  },
};
