<script setup>
import { ref, onMounted } from "vue";

const props = defineProps({
  token: {
    type: String,
    required: true,
  },
});

const activeTab = ref("slots");
const loading = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

const assignedExams = ref([]);
const mySlots = ref([]);
const bookings = ref([]);

const slotForm = ref({
  exam_id: "",
  slot_date: "",
  start_time: "10:00",
  end_time: "10:30",
  max_capacity: 1,
  meeting_link: "",
});

// Inline edit state for unbooked slots
const editingSlotId = ref(null);
const editSlotForm = ref({
  slot_date: "",
  start_time: "",
  end_time: "",
  max_capacity: 1,
  meeting_link: "",
});

// Active evaluation form state
const evaluatingBooking = ref(null);
const rubricMarks = ref({});
const directTotalMarks = ref(0);
const overallRemarks = ref("");

function authHeaders() {
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${props.token}`,
  };
}

function clearAlerts() {
  errorMessage.value = "";
  successMessage.value = "";
}

async function fetchAssignedExams() {
  const res = await fetch("/api/examiner/assigned-exams", { headers: authHeaders() });
  if (res.ok) assignedExams.value = await res.json();
}

async function fetchSlots() {
  const res = await fetch("/api/examiner/slots", { headers: authHeaders() });
  if (res.ok) mySlots.value = await res.json();
}

async function fetchBookings() {
  const res = await fetch("/api/examiner/bookings", { headers: authHeaders() });
  if (res.ok) bookings.value = await res.json();
}

async function createSlot() {
  clearAlerts();
  loading.value = true;
  try {
    const res = await fetch("/api/examiner/slots", {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify(slotForm.value),
    });
    const data = await res.json();
    if (!res.ok) {
      errorMessage.value = data.error || "Failed to create slot";
      return;
    }
    successMessage.value = "Exam slot created!";
    slotForm.value = {
      exam_id: "",
      slot_date: "",
      start_time: "10:00",
      end_time: "10:30",
      max_capacity: 1,
      meeting_link: "",
    };
    await fetchSlots();
  } finally {
    loading.value = false;
  }
}

function startEditSlot(slot) {
  clearAlerts();
  editingSlotId.value = slot.slot_id;
  editSlotForm.value = {
    slot_date: slot.slot_date,
    start_time: slot.start_time,
    end_time: slot.end_time,
    max_capacity: slot.max_capacity,
    meeting_link: slot.meeting_link || "",
  };
}

function cancelEditSlot() {
  editingSlotId.value = null;
}

async function saveEditSlot(slotId) {
  clearAlerts();
  loading.value = true;
  try {
    const res = await fetch(`/api/examiner/slots/${slotId}`, {
      method: "PUT",
      headers: authHeaders(),
      body: JSON.stringify(editSlotForm.value),
    });
    const data = await res.json();
    if (!res.ok) {
      errorMessage.value = data.error || "Failed to update slot";
      return;
    }
    successMessage.value = "Exam slot updated!";
    editingSlotId.value = null;
    await fetchSlots();
  } finally {
    loading.value = false;
  }
}

async function deleteSlot(slotId) {
  clearAlerts();
  const res = await fetch(`/api/examiner/slots/${slotId}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to delete slot";
    return;
  }
  successMessage.value = "Slot deleted!";
  await fetchSlots();
}

function openEvaluation(booking) {
  clearAlerts();
  evaluatingBooking.value = booking;
  overallRemarks.value = booking.remarks || "";
  directTotalMarks.value = booking.total_marks || 0;
  const map = {};
  for (const r of booking.rubrics || []) {
    map[r.rubric_id] = 0;
  }
  rubricMarks.value = map;
}

async function submitEvaluation() {
  clearAlerts();
  if (!evaluatingBooking.value) return;

  const b = evaluatingBooking.value;
  const scoresPayload = (b.rubrics || []).map((r) => ({
    rubric_id: r.rubric_id,
    marks_awarded: Number(rubricMarks.value[r.rubric_id] || 0),
  }));

  const res = await fetch("/api/examiner/evaluations", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({
      booking_id: b.booking_id,
      scores: scoresPayload,
      total_marks: Number(directTotalMarks.value || 0),
      remarks: overallRemarks.value,
    }),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to submit evaluation";
    return;
  }

  successMessage.value = `Evaluation saved! Total Marks: ${data.total_marks}`;
  evaluatingBooking.value = null;
  await fetchBookings();
}

function switchTab(tab) {
  clearAlerts();
  activeTab.value = tab;
  if (tab === "slots") {
    fetchAssignedExams();
    fetchSlots();
  } else {
    fetchBookings();
  }
}

onMounted(() => {
  fetchAssignedExams();
  fetchSlots();
  fetchBookings();
});
</script>

<template>
  <div class="mt-2">
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-3 gap-2">
      <div>
        <h4 class="mb-0 text-primary">Examiner Dashboard</h4>
        <small class="text-muted">Manage examination time slots and evaluate booked students.</small>
      </div>

      <div class="btn-group" role="group">
        <button type="button" class="btn btn-sm" :class="activeTab === 'slots' ? 'btn-primary' : 'btn-outline-primary'"
          @click="switchTab('slots')">
          Exam Slots ({{ mySlots.length }})
        </button>
        <button type="button" class="btn btn-sm"
          :class="activeTab === 'evaluations' ? 'btn-primary' : 'btn-outline-primary'"
          @click="switchTab('evaluations')">
          Student Evaluations ({{ bookings.length }})
        </button>
      </div>
    </div>

    <div v-if="errorMessage" class="alert alert-danger py-2">{{ errorMessage }}</div>
    <div v-if="successMessage" class="alert alert-success py-2">{{ successMessage }}</div>

    <!-- TAB 1: SLOTS -->
    <div v-if="activeTab === 'slots'">
      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h6 class="card-title mb-3">Create Examination Slot</h6>
          <div v-if="assignedExams.length === 0" class="text-muted small">
            No examinations have been assigned to you by the Admin yet.
          </div>
          <form v-else @submit.prevent="createSlot" class="row g-2">
            <div class="col-md-3">
              <label class="form-label small mb-1">Assigned Exam</label>
              <select v-model="slotForm.exam_id" class="form-select" required>
                <option value="">Select Exam</option>
                <option v-for="ex in assignedExams" :key="ex.exam_id" :value="ex.exam_id">
                  {{ ex.course_code }} - {{ ex.exam_name }}
                </option>
              </select>
            </div>
            <div class="col-md-2">
              <label class="form-label small mb-1">Date</label>
              <input v-model="slotForm.slot_date" type="date" class="form-control" required />
            </div>
            <div class="col-md-2">
              <label class="form-label small mb-1">Start Time</label>
              <input v-model="slotForm.start_time" type="time" class="form-control" required />
            </div>
            <div class="col-md-2">
              <label class="form-label small mb-1">End Time</label>
              <input v-model="slotForm.end_time" type="time" class="form-control" required />
            </div>
            <div class="col-md-1">
              <label class="form-label small mb-1">Seats</label>
              <input v-model.number="slotForm.max_capacity" type="number" min="1" class="form-control" required />
            </div>
            <div class="col-md-2 d-flex align-items-end">
              <button type="submit" class="btn btn-primary w-100" :disabled="loading">Add Slot</button>
            </div>
            <div class="col-12">
              <input v-model="slotForm.meeting_link" type="text" class="form-control form-control-sm"
                placeholder="Room Number or Online Meeting Link (optional)" />
            </div>
          </form>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h6 class="card-title mb-3">My Created Slots</h6>
          <div v-if="mySlots.length === 0" class="text-muted small">No slots created yet.</div>
          <table v-else class="table table-bordered table-sm align-middle mb-0">
            <thead>
              <tr>
                <th>Examination</th>
                <th>Date</th>
                <th>Time</th>
                <th>Seats (Avail/Max)</th>
                <th>Room / Link</th>
                <th style="width: 145px">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in mySlots" :key="s.slot_id">
                <td><strong>{{ s.course_code }}</strong> - {{ s.exam_name }}</td>

                <template v-if="editingSlotId === s.slot_id">
                  <td>
                    <input v-model="editSlotForm.slot_date" type="date" class="form-control form-control-sm" />
                  </td>
                  <td>
                    <div class="d-flex gap-1">
                      <input v-model="editSlotForm.start_time" type="time" class="form-control form-control-sm" />
                      <input v-model="editSlotForm.end_time" type="time" class="form-control form-control-sm" />
                    </div>
                  </td>
                  <td style="width: 95px">
                    <input v-model.number="editSlotForm.max_capacity" type="number" min="1" class="form-control form-control-sm" />
                  </td>
                  <td>
                    <input v-model="editSlotForm.meeting_link" type="text" class="form-control form-control-sm" placeholder="Room / Link" />
                  </td>
                  <td class="text-nowrap">
                    <button class="btn btn-success btn-sm me-1" :disabled="loading" @click="saveEditSlot(s.slot_id)">
                      Save
                    </button>
                    <button class="btn btn-secondary btn-sm" @click="cancelEditSlot">
                      Cancel
                    </button>
                  </td>
                </template>

                <template v-else>
                  <td>{{ s.slot_date }}</td>
                  <td>{{ s.start_time }} - {{ s.end_time }}</td>
                  <td>{{ s.available_seats }} / {{ s.max_capacity }}</td>
                  <td>
                    <a v-if="s.meeting_link && s.meeting_link.startsWith('http')" :href="s.meeting_link" target="_blank"
                      rel="noopener noreferrer" class="btn btn-outline-primary btn-sm">
                      Join Link
                    </a>
                    <span v-else>{{ s.meeting_link || "-" }}</span>
                  </td>
                  <td class="text-nowrap">
                    <button
                      class="btn btn-outline-primary btn-sm me-1"
                      :disabled="s.available_seats < s.max_capacity"
                      @click="startEditSlot(s)"
                    >
                      Edit
                    </button>
                    <button
                      class="btn btn-outline-danger btn-sm"
                      :disabled="s.available_seats < s.max_capacity"
                      @click="deleteSlot(s.slot_id)"
                    >
                      Delete
                    </button>
                  </td>
                </template>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 2: EVALUATIONS -->
    <div v-else>
      <div v-if="evaluatingBooking" class="card shadow-sm border-primary mb-4">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h6 class="mb-0 text-primary">
              Evaluate: {{ evaluatingBooking.student_name }} ({{ evaluatingBooking.exam_name }})
            </h6>
            <button class="btn btn-sm btn-outline-secondary" @click="evaluatingBooking = null">Cancel</button>
          </div>

          <form @submit.prevent="submitEvaluation">
            <div v-if="evaluatingBooking.rubrics && evaluatingBooking.rubrics.length > 0" class="row g-2 mb-3">
              <div v-for="r in evaluatingBooking.rubrics" :key="r.rubric_id" class="col-md-4">
                <label class="form-label small mb-1">
                  {{ r.criterion_name }} (Max: {{ r.max_marks }})
                </label>
                <input v-model.number="rubricMarks[r.rubric_id]" type="number" step="0.5" min="0" :max="r.max_marks"
                  class="form-control" required />
              </div>
            </div>

            <div v-else class="mb-3">
              <label class="form-label small">Total Marks (Max: {{ evaluatingBooking.max_marks }})</label>
              <input v-model.number="directTotalMarks" type="number" step="0.5" min="0"
                :max="evaluatingBooking.max_marks" class="form-control" required />
            </div>

            <div class="mb-3">
              <label class="form-label small">Examiner Remarks</label>
              <input v-model="overallRemarks" type="text" class="form-control" placeholder="Feedback or viva remarks" />
            </div>

            <button type="submit" class="btn btn-success btn-sm">Submit Evaluation</button>
          </form>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h6 class="card-title mb-3">Booked Students</h6>
          <div v-if="bookings.length === 0" class="text-muted small">No students have booked your slots yet.</div>
          <table v-else class="table table-bordered table-sm align-middle mb-0">
            <thead>
              <tr>
                <th>Student</th>
                <th>Exam</th>
                <th>Slot</th>
                <th>Status</th>
                <th>Marks</th>
                <th style="width: 110px">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in bookings" :key="b.booking_id">
                <td>{{ b.student_name }}<br /><small class="text-muted">{{ b.student_email }}</small></td>
                <td>{{ b.course_code }} - {{ b.exam_name }}</td>
                <td>{{ b.slot_date }} ({{ b.start_time }})</td>
                <td>
                  <span class="badge" :class="b.evaluated ? 'bg-success' : 'bg-warning text-dark'">
                    {{ b.evaluated ? "Evaluated" : "Pending" }}
                  </span>
                </td>
                <td>{{ b.total_marks !== null ? `${b.total_marks} / ${b.max_marks}` : "-" }}</td>
                <td>
                  <button class="btn btn-primary btn-sm" @click="openEvaluation(b)">
                    {{ b.evaluated ? "Edit Marks" : "Evaluate" }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
