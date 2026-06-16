<script setup>
import { ref, watch, onBeforeMount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { listRocks, uploadUrl } from '../api/rocks'

const route = useRoute()
const router = useRouter()

const rocks = ref([])
const loading = ref(false)
const error = ref(null)

const search = ref(route.query.search || '')
const sortOption = ref(route.query.sort || 'name-asc')

const SORT_OPTIONS = {
  'name-asc': { label: 'Name A–Z', sort: 'name', order: 'asc' },
  'name-desc': { label: 'Name Z–A', sort: 'name', order: 'desc' },
  'created-desc': { label: 'Newest first', sort: 'created_at', order: 'desc' },
  'created-asc': { label: 'Oldest first', sort: 'created_at', order: 'asc' },
}

let debounceTimer = null

async function fetchRocks() {
  loading.value = true
  error.value = null
  try {
    const { sort, order } = SORT_OPTIONS[sortOption.value]
    rocks.value = await listRocks({
      search: search.value || undefined,
      sort,
      order,
    })
  } catch (err) {
    error.value = err.message
    rocks.value = []
  } finally {
    loading.value = false
  }
}

function syncQueryParams() {
  const query = {}
  if (search.value) query.search = search.value
  if (sortOption.value !== 'name-asc') query.sort = sortOption.value
  router.replace({ query })
}

watch(search, () => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    syncQueryParams()
    fetchRocks()
  }, 300)
})

watch(sortOption, () => {
  syncQueryParams()
  fetchRocks()
})

onBeforeMount(fetchRocks)
</script>

<template>
  <div>
    <div class="mb-6 flex flex-wrap items-center gap-3">
      <input
        v-model="search"
        type="search"
        placeholder="Search rocks..."
        aria-label="Search rocks"
        class="min-w-48 flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-2 focus:ring-gray-300"
      />
      <select
        v-model="sortOption"
        aria-label="Sort rocks"
        class="rounded-md border border-gray-300 bg-white px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-2 focus:ring-gray-300"
      >
        <option
          v-for="(option, key) in SORT_OPTIONS"
          :key="key"
          :value="key"
        >
          {{ option.label }}
        </option>
      </select>
      <router-link
        to="/rocks/new"
        class="rounded-md bg-gray-800 px-4 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-gray-700"
      >
        Add New
      </router-link>
    </div>

    <p v-if="loading">Loading...</p>
    <p v-else-if="error">{{ error }}</p>

    <div v-else-if="rocks.length === 0">
      <p>No rocks found.</p>
    </div>

    <div v-else class="flex flex-row flex-wrap gap-4 mt-8 mx-auto">
      <article
        v-for="rock in rocks"
        :key="rock.id"
        class="w-48 cursor-pointer overflow-hidden rounded-md border-2 border-gray-300 shadow-md transition-transform duration-200 ease-out hover:scale-105 hover:shadow-lg"
      >
        <router-link :to="`/rocks/${rock.id}`" class="block">
          <img
            v-if="rock.image_filename"
            :src="uploadUrl(rock.image_filename)"
            :alt="rock.name"
            class="h-48 w-48 object-cover"
          />
          <p v-else class="flex h-48 w-48 items-center justify-center bg-gray-100 text-sm text-gray-500">
            No image available
          </p>
          <h2 class="p-3 text-lg font-semibold text-gray-800">{{ rock.name }}</h2>
        </router-link>
      </article>
    </div>
  </div>
</template>
