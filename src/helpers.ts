/**
 * Parse pagination params from a URLSearchParams / plain object.
 */
export function parsePagination(params: any) {
  const page = Math.max(1, parseInt(params.get?.('page') ?? params.page ?? '1', 10) || 1);
  const limit = Math.min(100, Math.max(1, parseInt(params.get?.('limit') ?? params.limit ?? '20', 10) || 20));
  const offset = (page - 1) * limit;
  return { page, limit, offset };
}

/**
 * Wrap data + count into the standard API envelope.
 */
export function paginate(data: any[], total: number, page: number, limit: number) {
  return {
    data,
    pagination: {
      total,
      page,
      limit,
      total_pages: Math.ceil(total / limit),
      has_next: page * limit < total,
      has_prev: page > 1,
    },
  };
}

/**
 * Send a JSON response.
 */
export function json(body: any, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' },
  });
}

/**
 * Send an HTML response.
 */
export function html(body: string, status = 200) {
  return new Response(body, {
    status,
    headers: { 'Content-Type': 'text/html', 'Access-Control-Allow-Origin': '*' },
  });
}

/**
 * Extract search params from a Request URL.
 */
export function searchParams(req: Request) {
  return new URL(req.url).searchParams;
}
