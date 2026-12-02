import { error, json, type RequestHandler } from '@sveltejs/kit';
import { env } from '$env/dynamic/private';
import {type EnrichedRecommendationResponse} from '$lib/types/recommendations';





export const POST: RequestHandler = async ({ request, fetch }) => {
    /*
    Handles POST requests from the frontend
    and forwards the search query to the AI service.
    */

    const serviceUrl = env.AI_SERVICE_URL;

    if(!serviceUrl) {
        error(503, 'AI service not configured');
    }

    // JSON -> JS object
    const { query } = await request.json();
    

    if (typeof query !== 'string' || !query.trim()) {
        error(400, 'Search query cannot be empty');
    }

    const result = await fetch(`${serviceUrl}/search`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            query: query.trim()
        }) // Serialize JavaScript object into a JSON string
    });

    if (!result.ok) {
        error(502, 'AI service failed');
    }

    // JSON -> JS object
    const data: EnrichedRecommendationResponse = await result.json();


    // JS object -> JSON HTTP response
    return json(data);
    
};