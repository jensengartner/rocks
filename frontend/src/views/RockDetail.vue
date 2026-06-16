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

    <div v-else-if="rock">
      <img
        v-if="rock.image_filename"
        :src="uploadUrl(rock.image_filename)"
        :alt="rock.name"
      />
      <p v-else>No image available</p>

      <h1>{{ rock.name }}</h1>

      <dl>
        <dt>Description</dt>
        <dd>{{ rock.description || '—' }}</dd>

        <dt>Chemical composition</dt>
        <dd>{{ rock.chemical_composition || '—' }}</dd>

        <dt>Identified class</dt>
        <dd>
          <template v-if="rock.identified_class">
            {{ rock.identified_class }}
            <span v-if="rock.identification_confidence != null">
              ({{ Math.round(rock.identification_confidence * 100) }}% confidence)
            </span>
          </template>
          <template v-else>—</template>
        </dd>

        <dt>Added</dt>
        <dd>{{ new Date(rock.created_at).toLocaleString() }}</dd>
      </dl>

      <router-link :to="`/rocks/${rock.id}/edit`">Edit</router-link>
      <button type="button" @click="handleDelete">Delete</button>
    </div>
  </div>
</template>
