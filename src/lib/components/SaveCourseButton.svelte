<script lang="ts">
    import { SavedCoursesStore } from "$lib/savedCourses.svelte";
    import { type SavedCourse } from "$lib/types/savedCourse";

    let { course, store }: {
        course: SavedCourse;
        store: SavedCoursesStore;
    } = $props();

    let saved = $derived(store.isSaved(course.id));

    function toggleSave() {
        if (saved) {
            store.removeCourse(course.id);
        }
        else {
            store.addCourse(course);
        }
    }

</script>

<button
    type="button"
    class:saved={saved}
    disabled={!store.initialized}
    aria-pressed={saved}
    onclick={toggleSave}
>
    {saved ? '✓ Saved' : 'Save'}
</button>


<style>
    button {
        min-width: 90px;
        white-space: nowrap;
    }

    button.saved {
        background: #f0ebf7;
        border-color: #b6a4cd;
        color: #70558f;
    }

    button.saved:hover:not(:disabled) {
        background: #e5daef;
        border-color: #9b7abc;
    }
</style>