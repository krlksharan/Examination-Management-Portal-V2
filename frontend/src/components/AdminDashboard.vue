<script setup>
import { ref, onMounted } from "vue";

const props = defineProps({
    token: {
        type: String,
        required: true,
    },
});

const courses = ref([]);
const loading = ref(false);
const errorMessage = ref("");
const successMessage = ref({
    course_code: "",
    course_name: "",
    description: "",
});


async function fetchCourses() {
    errorMessage.value = "";
    try {
        const res = await fetch("/api/admin/courses",
            {
                headers: {
                    Authorization: `Bearer ${props.token}`,
                },
            });
            const data = await res.json();

            if (!res.ok) {
                errorMessage.value = data.error || "Failed to load courses";
                return;
            }

            courses.value = data;
        } catch (err) {
            errorMessage.value = "Network error while loading courses";
        }
    }
</script>

<template>
    <div class="mt-3">
        <h3>Admin Dashboard - Manage Courses</h3>
        <div v-if="successMessage" class="alert alert-success py-2">{{  successMessage }}</div>
        <div v-if="errorMessage" class="alert" alert-danger py-2>{{ errorMessage }}</div>
    </div>

    <div class="card p-3 mb-4">
        <h5>Add New Course</h5>
        <form @submit.prevent="handleCreateCourse" class="row g-2">
            <div class="col-md-3">
                <input class="col-md-3">
                <input v-model="courseForm.course_code" type="text" class="form-control" placeholder="Course Name" required>
            </div>
            <div class="col-md-2">
                <button type="submit" class="btn btn-primary w-100" :disabled="loading"> {{ loading ? "Adding ...." : "Add Course" }}</button>
            </div>
        </form>
    </div>
    <div>
    <table class="table table-bordered table-sm">
      <thead>
        <tr>
          <th>Code</th>
          <th>Course Name</th>
          <th>Description</th>
          <th>Status</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="course in courses" :key="course.course_id">
          <td>{{ course.course_code }}</td>
          <td>{{ course.course_name }}</td>
          <td>{{ course.description || "-" }}</td>
          <td>{{ course.status }}</td>
          <td>
            <button
              type="button"
              class="btn btn-danger btn-sm"
              @click="handleDeleteCourse(course.course_id)"
            >
              Delete
            </button>
          </td>
        </tr>
        <tr v-if="courses.length === 0">
          <td colspan="5" class="text-center">No courses added yet.</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>       