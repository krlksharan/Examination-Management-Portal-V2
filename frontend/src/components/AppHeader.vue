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
  <header>
    <h1>Examination Management Portal - V2</h1>

    <div v-if="user">
      <span>{{ user.full_name }} ({{ user.role }})</span>
      <button type="button" @click="emit('logout')">
        Logout
      </button>
    </div>
  </header>
</template>
