<template>
  <div id="app">
    <header class="border-b border-gray-700 bg-gray-800 py-4 shadow-md">
      <div class="mx-[10%] px-4">
        <h1 class="text-xl font-semibold tracking-wide">
          <router-link
            to="/"
            class="text-white transition-colors hover:text-gray-200"
          >
            Rocks Collection
          </router-link>
        </h1>
      </div>
    </header>
    <main class="mx-[10%] pt-10">
      <router-view />
    </main>
  </div>
</template>
