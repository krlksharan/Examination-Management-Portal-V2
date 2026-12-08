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
  <header class="d-flex justify-content-between align-items-center border-bottom pb-2 mb-3">
    <h4 class="mb-0 text-primary">Examination Management Portal - V2</h4>
    <div v-if="user" class="d-flex align-items-center gap-2">
      <span class="badge bg-secondary text-uppercase">{{ user.role }}</span>
      <span class="small">{{ user.full_name }}</span>
      <button type="button" class="btn btn-outline-danger btn-sm" @click="emit('logout')">
        Logout
      </button>
    </div>
  </header>
</template>
