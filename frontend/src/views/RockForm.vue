<script setup>
import { ref, computed, onBeforeMount, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getRock, createRock, updateRock, uploadUrl } from '../api/rocks'

const props = defineProps({
  id: {
    type: [String, Number],
    default: null,
  },
})

const router = useRouter()
const route = useRoute()

const isEdit = computed(() => route.name === 'rock-edit')

const name = ref('')
const description = ref('')
const chemicalComposition = ref('')
const identifiedClass = ref('')
const identificationConfidence = ref(null)
const imageFile = ref(null)
const previewUrl = ref(null)
const existingImageFilename = ref(null)

const loading = ref(false)
const saving = ref(false)
const error = ref(null)

function onImageSelected(event) {
  const file = event.target.files?.[0]
  if (previewUrl.value) {
    URL.revokeObjectURL(previewUrl.value)
    previewUrl.value = null
  }
  imageFile.value = file || null
  if (file) {
    previewUrl.value = URL.createObjectURL(file)
  }
}

function buildFormData() {
  const formData = new FormData()
  formData.append('name', name.value.trim())
  formData.append('description', description.value)
  formData.append('chemical_composition', chemicalComposition.value)
  if (identifiedClass.value) {
    formData.append('identified_class', identifiedClass.value)
  }
  if (identificationConfidence.value != null) {
    formData.append('identification_confidence', String(identificationConfidence.value))
  }
  if (imageFile.value) {
    formData.append('image', imageFile.value)
  }
  return formData
}

async function loadRock() {
  if (!isEdit.value) return
  loading.value = true
  error.value = null
  try {
    const rock = await getRock(props.id)
    name.value = rock.name
    description.value = rock.description || ''
    chemicalComposition.value = rock.chemical_composition || ''
    identifiedClass.value = rock.identified_class || ''
    identificationConfidence.value = rock.identification_confidence
    existingImageFilename.value = rock.image_filename
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

async function handleSubmit() {
  if (!name.value.trim()) {
    error.value = 'Name is required.'
    return
  }

  saving.value = true
  error.value = null
  try {
    const formData = buildFormData()
    if (isEdit.value) {
      const rock = await updateRock(props.id, formData)
      router.push(`/rocks/${rock.id}`)
    } else {
      const rock = await createRock(formData)
      router.push(`/rocks/${rock.id}`)
    }
  } catch (err) {
    error.value = err.message
  } finally {
    saving.value = false
  }
}

onBeforeMount(loadRock)

onUnmounted(() => {
  if (previewUrl.value) {
    URL.revokeObjectURL(previewUrl.value)
  }
})
</script>

<template>
  <div>
    <h1>{{ isEdit ? 'Edit Rock' : 'Add Rock' }}</h1>

    <p v-if="loading">Loading...</p>
    <p v-else-if="error">{{ error }}</p>

    <form v-else @submit.prevent="handleSubmit">
      <div>
        <label for="name">Name *</label>
        <input id="name" v-model="name" type="text" required />
      </div>

      <div>
        <label for="description">Description</label>
        <textarea id="description" v-model="description" rows="4" />
      </div>

      <div>
        <label for="chemical-composition">Chemical composition</label>
        <input id="chemical-composition" v-model="chemicalComposition" type="text" />
      </div>

      <div>
        <label for="image">Image</label>
        <input id="image" type="file" accept="image/jpeg,image/png,image/webp" @change="onImageSelected" />
        <img
          v-if="previewUrl"
          :src="previewUrl"
          alt="Selected image preview"
        />
        <img
          v-else-if="existingImageFilename"
          :src="uploadUrl(existingImageFilename)"
          :alt="name || 'Rock image'"
        />
      </div>

      <div>
        <button
          type="button"
          disabled
          title="ML identification coming soon"
        >
          Identify Rock
        </button>
      </div>

      <div v-if="identifiedClass">
        <p>Identified class: {{ identifiedClass }}</p>
      </div>

      <div>
        <button type="submit" :disabled="saving">
          {{ saving ? 'Saving...' : isEdit ? 'Save Changes' : 'Create Rock' }}
        </button>
        <router-link :to="isEdit ? `/rocks/${id}` : '/'">Cancel</router-link>
      </div>
    </form>
  </div>
</template>
