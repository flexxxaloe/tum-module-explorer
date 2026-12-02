<script lang="ts">
    
    import {type EnrichedRecommendationResponse, type EnrichedRecommendation} from '$lib/types/recommendations';
    
    import { SavedCoursesStore } from '$lib/savedCourses.svelte';
    import { getContext } from 'svelte';
    import { page } from '$app/state';
    import { resolve } from '$app/paths';
    import SaveCourseButton from '$lib/components/SaveCourseButton.svelte';

    const store = getContext<SavedCoursesStore>('savedCourses');

    let query = $state("");
    let loading = $state(false);
    let recommendations = $state<EnrichedRecommendation[]>([]);
    let fallbackMessage = $state<string | null>(null);
    let errorMessage = $state<string | null>(null);

    async function sendSearchQuery() {
        if (loading || !query.trim()) {
            return;
        }

        loading = true;
        errorMessage = null;
        fallbackMessage = null;
        recommendations = [];


        try {
            const response = await fetch(resolve('/api/ai-search'), {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: query.trim()
            })
        });

        if (!response.ok) {
            throw new Error('AI search failed');
        }

        const data: EnrichedRecommendationResponse = await response.json();

        recommendations = data.recommendations;
        fallbackMessage = data.fallback_message;

        } catch {
            errorMessage = 'AI search failed. Please try again.';
        } finally {
            loading = false;
        }
    } 

</script>


<main class="ai-search">
    <h1>AI Search</h1>

    <div class="page-description">
        <p>
            Search for courses based on your interests and preferences using AI.
        </p>

        <p>
            Describe what you want to learn and discover relevant courses.
        </p>
    </div>

<div class="search">
    <form class="search-controls"
        onsubmit={(event) => { 
            event.preventDefault(); 
            sendSearchQuery(); 
        }}
    >
        <input type="text" name="search" bind:value={query} placeholder="e.g. I want to learn backend development..." 
            aria-label="Describe your learning interests"
            required />
        <button
            type="submit"
            disabled={loading || !query.trim()}
        >
            {loading ? 'Searching...' : 'Search'}
        </button>
    </form>

    

    {#if recommendations.length > 0}
        <div class="refresh-status">
            {recommendations.length} recommendations found.
        </div>
    {/if}
</div>

{#if loading}
    <div class="search-message" role="status">
        <span class="spinner" aria-hidden="true"></span>
        Searching for relevant courses...
    </div>

{:else if errorMessage}
    <div class="search-message error-message" role="alert">
        {errorMessage}
    </div>

{:else if fallbackMessage}
    <div class="search-message" role="status">
        {fallbackMessage}
    </div>

{:else if recommendations.length > 0}
<div class="table-container">
    <table id="courses-table">
        <thead>
            <tr>
                <th>Area</th>
                <th>Title</th>
                <th class="ects-column">ECTS</th>
                <th>Relevance</th>
                <th>Save</th>
            </tr>
        </thead>

        <tbody>
            {#each recommendations as recommendation (recommendation.id)}
                <tr>
                    <td class="course-category">
                        {recommendation.category}
                    </td>

                    <td class="course-title-cell">
                        <a class="course-title" href={resolve(`/courses/${recommendation.id}${page.url.search}`)}>
                            {recommendation.title}
                        </a>
                    </td>

                    <td class="course-ects">{recommendation.ects ?? '-'}</td>

                    <td class="course-relevance">{recommendation.relevance_explanation ?? '-'}</td>

                    <td class="save-column">
                        <SaveCourseButton
                            course={{
                                id: recommendation.id,
                                title: recommendation.title,
                                ects: recommendation.ects ?? null
                            }}
                            store={store}
                        />
                    </td>
                </tr>
            {/each}
        </tbody>
    </table>
</div>
{/if}
</main>

<style>
    .ai-search {
        max-width: 1248px;
        margin: 0 auto;
        padding: 0 24px 40px;
    }

    /* -------------------- */
    /* PAGE DESCRIPTION */
    /* -------------------- */

    .ai-search h1 {
        margin: 42px 0 18px;
        max-width: none;
    }

    .page-description {
        margin-bottom: 24px;

        color: #756d7d;
        font-size: 15px;
        line-height: 1.6;
    }

    .page-description p {
        margin: 4px 0;
    }

    /* -------------------- */
    /* AI SEARCH */
    /* -------------------- */

    .ai-search .search {
        margin: 0 0 24px;
        max-width: none;
    }

    .ai-search .search-controls {
        gap: 12px;
    }

    .ai-search input[name="search"] {
        min-width: 0;
        padding: 12px 14px;

        font-size: 15px;
    }

    .ai-search input::placeholder {
        color: #9a929f;
    }

    .search-controls button {
        min-width: 120px;
        padding: 12px 18px;
    }

    .refresh-status {
        margin-top: 16px;
    }

    /* -------------------- */
    /* STATUS MESSAGES */
    /* -------------------- */

    .search-message {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 12px;

        padding: 24px;
        margin: 20px 0;

        background: #f0ebf7;
        border: 1px solid #e0d6ed;
        border-radius: 10px;

        color: #70558f;
        font-size: 15px;
        line-height: 1.6;
        text-align: center;
    }

    .error-message {
        background: #fcf0f2;
        border-color: #ebcdd5;
        color: #a64b61;
    }

    /* -------------------- */
    /* LOADING SPINNER */
    /* -------------------- */

    .spinner {
        flex-shrink: 0;
        width: 20px;
        height: 20px;

        border: 2px solid #ddd2e9;
        border-top-color: #8566a7;
        border-radius: 50%;

        animation: spin 0.8s linear infinite;
    }

    @keyframes spin {
        to {
            transform: rotate(360deg);
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .spinner {
            animation: none;
        }
    }

    /* -------------------- */
    /* RECOMMENDATIONS TABLE */
    /* -------------------- */

    .table-container {
        width: 100%;
        overflow-x: auto;
    }

    .ai-search table {
        width: 100%;
        min-width: 800px;
        max-width: none;

        margin: 0;
        table-layout: fixed;
    }

    .ai-search th {
        text-align: left;
    }

    .ai-search th:nth-child(1),
    .ai-search td:nth-child(1) {
        width: 14%;
    }

    .ai-search th:nth-child(2),
    .ai-search td:nth-child(2) {
        width: 28%;
    }

    .ai-search th:nth-child(3),
    .ai-search td:nth-child(3) {
        width: 8%;
        text-align: center;
    }

    .ai-search th:nth-child(4),
    .ai-search td:nth-child(4) {
        width: 38%;
    }

    .ai-search th:nth-child(5),
    .ai-search td:nth-child(5) {
        width: 12%;
        text-align: center;
    }

    .ai-search td {
        padding: 20px 14px;
    }

    .ai-search .course-category {
        font-size: 13px;
        overflow-wrap: anywhere;
    }

    .course-title-cell {
        overflow-wrap: anywhere;
    }

    .course-relevance {
        color: #705c85;

        font-size: 14px;
        line-height: 1.65;
        font-weight: 400;
        overflow-wrap: anywhere;
    }

    .save-column {
        vertical-align: middle;
    }

    /* -------------------- */
    /* MOBILE */
    /* -------------------- */

    @media (max-width: 600px) {
        .ai-search {
            padding: 0 16px 32px;
        }

        .ai-search .search-controls {
            flex-direction: column;
            align-items: stretch;
        }

        .ai-search input[name="search"] {
            width: 100%;
        }

        .search-controls button {
            width: 100%;
        }
    }
</style>