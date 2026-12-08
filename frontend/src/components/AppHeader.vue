<script setup>
defineProps({
  user: {
    type: Object,
    default: null,
  },
});

const emit = defineEmits(["logout"]);
</script>

<template>
  <header class="d-flex justify-content-between align-items-center border-bottom pb-3">
    <h1 class="h4 mb-0">Examination Management Portal - V2</h1>
    <div v-if="user" class="d-flex align-items-center gap-3">
      <span>{{ user.full_name }}</span>
      <button type="button" class="btn btn-outline-danger btn-sm" @click="emit('logout')">Logout</button>
    </div>
  </header>
</template>
