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

    <main class="mt-3">
      <section v-if="isAuthenticated">
        <!-- Welcome wali patti: alert-light = halka grey background, border = line, d-flex = ek line mein -->
        <div class="alert alert-light border d-flex justify-content-between align-items-center py-2">
          <h2 class="h5 mb-0">Welcome, {{ currentUser.full_name }}</h2>
          <span class="text-muted small">
            {{ currentUser.email }}
            <span class="badge text-bg-secondary text-capitalize ms-2">{{ currentUser.role }}</span>
          </span>
        </div>

        <!-- Admin ka page alag component hai. Token props se bheja -->
        <AdminDashboard v-if="currentUser.role === 'admin'" :token="token" />

        <div v-else-if="currentUser.role === 'examiner'" class="card">
          <div class="card-body">
            <h3 class="h5">Examiner Dashboard</h3>
            <p class="text-muted mb-0">View assigned examinations, create slots, see booked students and evaluate them.</p>
          </div>
        </div>

        <div v-else-if="currentUser.role === 'student'" class="card">
          <div class="card-body">
            <h3 class="h5">Student Dashboard</h3>
            <p class="text-muted mb-0">View available examinations, book slots, see your schedule and published results.</p>
          </div>
        </div>
      </section>

      <AuthView v-else @authenticated="handleAuthenticated" />
    </main>

    <AppFooter />
  </div>
</template>
