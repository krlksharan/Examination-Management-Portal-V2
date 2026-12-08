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
        <h2>Welcome, {{ currentUser.full_name }}</h2>
        <p>Email: {{ currentUser.email }} | Role: {{ currentUser.role }}</p>

        <div v-if="currentUser.role === 'admin'" :token="token">
          <h3>Admin Dashboard</h3>
          <p>Courses, examinations, rubrics, examiners, slots, bookings aur results manage karein.</p>
        </div>

        <div v-else-if="currentUser.role === 'examiner'">
          <h3>Examiner Dashboard</h3>
          <p>Assigned examinations, slots, booked students aur rubric evaluations dekhein.</p>
        </div>

        <div v-else-if="currentUser.role === 'student'">
          <h3>Student Dashboard</h3>
          <p>Available examinations, slot bookings, schedule aur published results dekhein.</p>
        </div>
      </section>

      <AuthView v-else @authenticated="handleAuthenticated" />
    </main>

    <AppFooter />
  </div>
</template>
