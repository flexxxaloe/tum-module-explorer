import type { RequestHandler } from './$types';
import { db } from '$lib/server/db';
import { courses } from '$lib/server/db/schema';


const SITE_URL = 'https://tum-module-explorer.vercel.app';

export const GET: RequestHandler = async () => {
  const staticRoutes = ['', '/ai-search'];


  const coursesIds: { id: string | number }[] = await db.select({ id: courses.id }).from(courses);

  const urls = [
    ...staticRoutes.map((path) => `${SITE_URL}${path}`),
    ...coursesIds.map((c) => `${SITE_URL}/courses/${c.id}`)
  ];

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.map((url) => `  <url><loc>${url}</loc></url>`).join('\n')}
</urlset>`;

  return new Response(xml, {
    headers: {
      'Content-Type': 'application/xml',
      'Cache-Control': 'max-age=0, s-maxage=3600'
    }
  });
};