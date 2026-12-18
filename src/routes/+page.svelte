<script lang="ts">
    import type { PageProps } from './$types';


    import { SavedCoursesStore } from '$lib/savedCourses.svelte';
    import { getContext } from 'svelte';

    const store = getContext<SavedCoursesStore>('savedCourses');

    import { goto } from '$app/navigation';
    import { resolve } from '$app/paths';
    import { page } from '$app/state';
    import { SvelteURLSearchParams } from 'svelte/reactivity';
	import SaveCourseButton from '$lib/components/SaveCourseButton.svelte';
    
    let { data }: PageProps = $props();
    
    const ectsOptions = Array.from({ length: 10 }, (_, i) => i + 1); // (_, i) элемент и его индекс
    
    
    let selectedEcts = $state<number | string>(
        data.ectsParam ? Number(data.ectsParam) : ''
    );
    let categoryTypes = $state(['Practical Course', 'Seminar Course', 'Elective Modules', 'Support Electives', 'Theory Modules']);
    let selectedCourseType = $state(data.categoryParam ?? 'Elective Modules');

    let searchParam = $state(data.searchParam ?? '');

    const semesterOptions = ['26W', '27S'];
    let selectedSemester = $state(data.selectedSemester ?? '26W');

    const currentPage = $derived(data.page ?? 1);
    // $derived — формула от других значений: её никто не присваивает, Svelte пересчитывает её, когда меняется то, от чего она зависит.
    
    const totalPages = $derived(
    Math.ceil((data.totalCourses ?? 0) / (data.pageSize ?? 20))
    );

    // Тип `/?${string}` — не косметика: resolve() принимает только известный шаблон маршрута.
    function getPageUrl(page: number): `/?${string}` {
        const params = new SvelteURLSearchParams(); // кодирует пробелы и прочие символы в query

        params.set('category_type', selectedCourseType);
        params.set('ects_number', String(selectedEcts));
        params.set('page', String(page));

        params.set('semester', selectedSemester);
        
        // Пустую строку и пробелы в URL не кладём: для сервера это то же, что параметра нет.
        if (searchParam.trim()) {
            params.set('search', searchParam);
        }

        return `/?${params.toString()}`;
    }

    async function goNext(page: number) {
        // Делает переход через SvelteKit и сохраняет текущую позицию скролла
        await goto(resolve(getPageUrl(page)), {
            noScroll: true
        });

        document
            .getElementById('courses-table')
            ?.scrollIntoView({ behavior: 'smooth', block: 'start' }); // прокрутить чтобы элемент был виден, плавно прокрутить к началу таблицы

    }

    async function goPrevious(page: number) {
        await goto(resolve(getPageUrl(page)), {
            noScroll: true
        });
        
        document
            .getElementById('pagination')
            ?.scrollIntoView({
                behavior: 'auto',
                block: 'end'
            }); // прокрутить чтобы элемент был виден, мгновенно прокрутить к концу таблицы
        
        window.scrollBy({
            top: 80,
            behavior: 'auto'
        }); // прокрутить на 80 пикселей вниз, мгновенно
    }
</script>

<svelte:head>
    <title>TUM Module Explorer — Search & Filter TUM Courses</title>

    <meta 
        name="description" 
        content="Browse, search, and filter TUM courses with AI-powered semantic search." 
    />

    <link rel="canonical" href="https://tum-module-explorer.vercel.app/" />

    <meta property="og:type" content="website" />
    <meta property="og:title" content="TUM Module Explorer" />
    <meta 
        property="og:description" 
        content="Browse, filter, and discover TUM modules with AI-powered semantic search." 
    />
    <meta property="og:url" content="https://tum-module-explorer.vercel.app/" />

</svelte:head>

<h1>Modules of Master Computer Science</h1> 
<form method="GET" class="search">
    <div class="search-controls">
        <label>
            <select id="semester" name="semester" bind:value={selectedSemester}>
                {#each semesterOptions as semester (semester)}
                    <option value={semester}>{semester}</option>
                {/each}
            </select>
        </label>
        <label for="ects">
            Choose number of ECTS:
            <select id="ects" name="ects_number" bind:value={selectedEcts}>
                <option value="">All ects</option>
                {#each ectsOptions as ects (ects)}
                    <option value={ects}>{ects}</option>
                {/each}
            </select>
            
        </label>
        <label for="category">
            Choose a category:
            <select id="category" name="category_type" bind:value={selectedCourseType}>
                {#each categoryTypes as courseType (courseType)}
                    <option value={courseType}>{courseType}</option>
                {/each}
            </select>
            
        </label>

        <button type="submit">Search</button>

        <input name="search" placeholder="Search for a course" />
    </div>
</form>

<table id="courses-table">
    <thead>
        <tr>
            <th>Area</th>
            <th>Title</th>
            <th class="ects-column">ECTS</th>
            <th>Save</th>
        </tr>
    </thead>

    <tbody>
        {#each data.courses as course (course.tumNodeId)}
            <tr>
                <td>{course.categoryPath ?? '-'}</td>
                <td class="course-title-cell">
                    <a class="course-title" href={resolve(`/courses/${course.id}${page.url.search}`)}>
                        {course.title}
                    </a>
                </td>
                <td class="course-ects">{course.ects ?? '-'}</td>
                <td>
                    <SaveCourseButton
                        course = {{
                            id: course.id,
                            title: course.title,
                            ects: course.ects ?? null
                        }}
                        store={store}
                    />
                </td>
            </tr>
        {/each}
    </tbody>
</table>
{#if totalPages > 1}
    <div class="pagination" id="pagination">
        {#if currentPage  > 1}
            <a href={resolve(getPageUrl(currentPage  - 1))}
                onclick={(event) => {
                        event.preventDefault();

                        goPrevious(currentPage - 1);
                    }}
            >
                Previous
            </a>
        {/if}

        <span>
            Page {currentPage} of {totalPages}
        </span>

        {#if currentPage  < totalPages}
            <a href={resolve(getPageUrl(currentPage  + 1))}
                onclick={(event) => {
                        // href остаётся настоящей ссылкой (новая вкладка, копирование).
                        // Клик перехватываем, чтобы перейти через goto и прокрутить таблицу самим.
                        event.preventDefault();

                        goNext(currentPage + 1);
                    }}
            >
                Next
            </a>
        {/if}
    </div>
{/if}

<style>
    #courses-table {
        table-layout: fixed;
    }

    /* AREA */
    #courses-table th:nth-child(1),
    #courses-table td:nth-child(1) {
        width: 28%;
        text-align: left;
    }

    /* TITLE */
    #courses-table th:nth-child(2),
    #courses-table td:nth-child(2) {
        width: 50%;
        text-align: left;
    }

    /* ECTS */
    #courses-table th:nth-child(3),
    #courses-table td:nth-child(3) {
        width: 8%;
        text-align: center;
    }

    /* SAVE */
    #courses-table th:nth-child(4),
    #courses-table td:nth-child(4) {
        width: 14%;
        text-align: center;
    }

    .course-title-cell {
        overflow-wrap: anywhere;
    }

    #courses-table td:last-child {
        padding: 20px 8px;
    }
</style>