<script setup>
import { ref, onBeforeMount } from 'vue'
import { useRouter } from 'vue-router'
import { getRock, deleteRock, uploadUrl } from '../api/rocks'

const props = defineProps({
  id: {
    type: [String, Number],
    required: true,
  },
})

const router = useRouter()
const rock = ref(null)
const loading = ref(false)
const error = ref(null)

async function fetchRock() {
  loading.value = true
  error.value = null
  try {
    rock.value = await getRock(props.id)
  } catch (err) {
    error.value = err.message
    rock.value = null
  } finally {
    loading.value = false
  }
}

async function handleDelete() {
  if (!window.confirm(`Delete "${rock.value.name}"? This cannot be undone.`)) {
    return
  }
  try {
    await deleteRock(props.id)
    router.push('/')
  } catch (err) {
    error.value = err.message
  }
}

onBeforeMount(fetchRock)
</script>

<template>
  <div>
    <p v-if="loading">Loading...</p>
    <p v-else-if="error">{{ error }}</p>

    <div
      v-else-if="rock"
      class="overflow-hidden rounded-lg border-2 border-gray-300 bg-white shadow-lg"
    >
      <div class="flex flex-col md:flex-row">
        <div class="shrink-0 md:w-80 lg:w-96">
          <img
            v-if="rock.image_filename"
            :src="uploadUrl(rock.image_filename)"
            :alt="rock.name"
            class="h-64 w-full object-cover md:h-full md:min-h-80"
          />
          <p
            v-else
            class="flex h-64 w-full items-center justify-center bg-gray-100 text-gray-500 md:min-h-80"
          >
            No image available
          </p>
        </div>

        <div class="flex flex-1 flex-col p-6 md:p-8">
          <h1 class="mb-6 text-3xl font-bold text-gray-900">{{ rock.name }}</h1>

          <dl class="flex-1 space-y-5">
            <div>
              <dt class="text-sm font-semibold tracking-wide text-gray-500 uppercase">
                Description
              </dt>
              <dd class="mt-1 text-gray-800">{{ rock.description || '—' }}</dd>
            </div>

            <div>
              <dt class="text-sm font-semibold tracking-wide text-gray-500 uppercase">
                Chemical composition
              </dt>
              <dd class="mt-1 text-gray-800">{{ rock.chemical_composition || '—' }}</dd>
            </div>

            <div>
              <dt class="text-sm font-semibold tracking-wide text-gray-500 uppercase">
                Identified class
              </dt>
              <dd class="mt-1 text-gray-800">
                <template v-if="rock.identified_class">
                  {{ rock.identified_class }}
                  <span v-if="rock.identification_confidence != null">
                    ({{ Math.round(rock.identification_confidence * 100) }}% confidence)
                  </span>
                </template>
                <template v-else>—</template>
              </dd>
            </div>

            <div>
              <dt class="text-sm font-semibold tracking-wide text-gray-500 uppercase">
                Added
              </dt>
              <dd class="mt-1 text-gray-800">
                {{ new Date(rock.created_at).toLocaleString() }}
              </dd>
            </div>
          </dl>

          <div class="mt-8 flex flex-wrap gap-3">
            <router-link
              :to="`/rocks/${rock.id}/edit`"
              class="rounded-md bg-gray-800 px-4 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-gray-700"
            >
              Edit
            </router-link>
            <button
              type="button"
              class="cursor-pointer rounded-md border-2 border-red-300 bg-white px-4 py-2 text-sm font-medium text-red-700 shadow-sm transition-colors hover:bg-red-50"
              @click="handleDelete"
            >
              Delete
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
