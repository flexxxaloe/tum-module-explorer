export type EnrichedRecommendation = {
    id: number;
    title: string;
    ects: number | null;
    category: string;
    courseUrl: string | null;
    relevance_explanation: string;
};

export type EnrichedRecommendationResponse = {
    recommendations: EnrichedRecommendation[];
    fallback_message: string | null;
};
