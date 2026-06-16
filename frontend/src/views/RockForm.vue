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
const nameError = ref(false)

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
    nameError.value = true
    return
  }

  nameError.value = false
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
    <h1 class="mb-8 text-3xl font-bold text-gray-900">
      {{ isEdit ? 'Edit Rock' : 'Add Rock' }}
    </h1>

    <p v-if="loading" class="text-gray-600">Loading...</p>

    <form
      v-else
      class="overflow-hidden rounded-lg border-2 border-gray-300 bg-white shadow-lg"
      @submit.prevent="handleSubmit"
    >
      <p
        v-if="error"
        class="border-b border-red-200 bg-red-50 px-6 py-3 text-sm text-red-700"
      >
        {{ error }}
      </p>

      <div class="flex flex-col lg:flex-row">
        <div
          class="shrink-0 border-b border-gray-200 bg-gray-50 p-6 lg:w-80 lg:border-r lg:border-b-0 xl:w-96"
        >
          <label
            for="image"
            class="mb-2 block text-sm font-semibold tracking-wide text-gray-500 uppercase"
          >
            Image
          </label>
          <input
            id="image"
            type="file"
            accept="image/jpeg,image/png,image/webp"
            class="mb-4 block w-full text-sm text-gray-600 file:mr-4 file:cursor-pointer file:rounded-md file:border-0 file:bg-gray-800 file:px-4 file:py-2 file:text-sm file:font-medium file:text-white hover:file:bg-gray-700"
            @change="onImageSelected"
          />
          <img
            v-if="previewUrl"
            :src="previewUrl"
            alt="Selected image preview"
            class="h-48 w-full rounded-md border border-gray-200 object-cover"
          />
          <img
            v-else-if="existingImageFilename"
            :src="uploadUrl(existingImageFilename)"
            :alt="name || 'Rock image'"
            class="h-48 w-full rounded-md border border-gray-200 object-cover"
          />
          <p
            v-else
            class="flex h-48 w-full items-center justify-center rounded-md border border-dashed border-gray-300 bg-white text-sm text-gray-500"
          >
            No image selected
          </p>
          <button
            type="button"
            disabled
            title="ML identification coming soon"
            class="mt-4 cursor-not-allowed rounded-md border-2 border-gray-200 bg-gray-100 px-4 py-2 text-sm font-medium text-gray-400"
          >
            Identify Rock
          </button>
        </div>

        <div class="flex flex-1 flex-col gap-5 p-6 md:p-8">
          <div>
            <label
              for="name"
              class="mb-1 block text-sm font-semibold tracking-wide text-gray-500 uppercase"
            >
              Name <span class="text-red-600">*</span>
            </label>
            <input
              id="name"
              v-model="name"
              type="text"
              required
              class="w-full rounded-md border px-3 py-2 text-sm shadow-sm focus:outline-none focus:ring-2"
              :class="
                nameError
                  ? 'border-red-500 focus:border-red-500 focus:ring-red-200'
                  : 'border-gray-300 focus:border-gray-500 focus:ring-gray-300'
              "
              @input="nameError = false"
            />
          </div>

          <div>
            <label
              for="description"
              class="mb-1 block text-sm font-semibold tracking-wide text-gray-500 uppercase"
            >
              Description
            </label>
            <textarea
              id="description"
              v-model="description"
              rows="4"
              class="w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-2 focus:ring-gray-300"
            />
          </div>

          <div>
            <label
              for="chemical-composition"
              class="mb-1 block text-sm font-semibold tracking-wide text-gray-500 uppercase"
            >
              Chemical composition
            </label>
            <input
              id="chemical-composition"
              v-model="chemicalComposition"
              type="text"
              class="w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-2 focus:ring-gray-300"
            />
          </div>

          <p
            v-if="identifiedClass"
            class="rounded-md border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-gray-700"
          >
            Identified class: {{ identifiedClass }}
          </p>

          <div class="mt-2 flex flex-wrap gap-3">
            <button
              type="submit"
              :disabled="saving"
              class="rounded-md bg-gray-800 px-4 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-gray-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {{ saving ? 'Saving...' : isEdit ? 'Save Changes' : 'Create Rock' }}
            </button>
            <router-link
              :to="isEdit ? `/rocks/${id}` : '/'"
              class="rounded-md border-2 border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 shadow-sm transition-colors hover:bg-gray-50"
            >
              Cancel
            </router-link>
          </div>
        </div>
      </div>
    </form>
  </div>
</template>
