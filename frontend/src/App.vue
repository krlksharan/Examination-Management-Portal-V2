<script setup>
import { ref, computed } from "vue";
import AppHeader from "./components/AppHeader.vue";
import AppFooter from "./components/AppFooter.vue";
import AuthView from "./components/AuthView.vue";
import AdminDashboard from "./components/AdminDashboard.vue";

const token = ref(localStorage.getItem("emp_token") || "");
const currentUser = ref(
  JSON.parse(localStorage.getItem("emp_user") || "null")
);

const isAuthenticated = computed(() => Boolean(token.value && currentUser.value));

function handleAuthenticated(payload) {
  token.value = payload.token;
  currentUser.value = payload.user;
  localStorage.setItem("emp_token", payload.token);
  localStorage.setItem("emp_user", JSON.stringify(payload.user));
}

function handleLogout() {
  token.value = "";
  currentUser.value = null;
  localStorage.removeItem("emp_token");
  localStorage.removeItem("emp_user");
}
</script>

<template>
  <div class="container py-3">
    <AppHeader :user="currentUser" @logout="handleLogout" />

        <main>
      <section v-if="isAuthenticated">
        <AdminDashboard v-if="currentUser.role === 'admin'" :token="token" />

        <div v-else-if="currentUser.role === 'examiner'" class="card shadow-sm p-3 mb-3">
          <h4 class="text-primary">Examiner Dashboard</h4>
          <p class="text-muted mb-0">View assigned examinations, slots, booked students, and rubric evaluations.</p>
        </div>

        <div v-else-if="currentUser.role === 'student'" class="card shadow-sm p-3 mb-3">
          <h4 class="text-primary">Student Dashboard</h4>
          <p class="text-muted mb-0">View available examinations, slot bookings, schedules, and published results.</p>
        </div>
      </section>

      <AuthView v-else @authenticated="handleAuthenticated" />
    </main>


    <AppFooter />
  </div>
</template>
