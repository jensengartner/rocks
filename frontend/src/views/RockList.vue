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
    <div>
      <input
        v-model="search"
        type="search"
        placeholder="Search rocks..."
        aria-label="Search rocks"
      />
      <select v-model="sortOption" aria-label="Sort rocks">
        <option
          v-for="(option, key) in SORT_OPTIONS"
          :key="key"
          :value="key"
        >
          {{ option.label }}
        </option>
      </select>
      <router-link to="/rocks/new">Add New</router-link>
    </div>

    <p v-if="loading">Loading...</p>
    <p v-else-if="error">{{ error }}</p>

    <div v-else-if="rocks.length === 0">
      <p>No rocks found.</p>
    </div>

    <div v-else>
      <article v-for="rock in rocks" :key="rock.id">
        <router-link :to="`/rocks/${rock.id}`">
          <img
            v-if="rock.image_filename"
            :src="uploadUrl(rock.image_filename)"
            :alt="rock.name"
          />
          <p v-else>No image available</p>
          <h2>{{ rock.name }}</h2>
        </router-link>
      </article>
    </div>
  </div>
</template>
