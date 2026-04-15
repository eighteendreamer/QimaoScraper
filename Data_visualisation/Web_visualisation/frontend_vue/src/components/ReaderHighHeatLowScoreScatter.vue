<template>
  <div class="trap-list-container">
    <div class="table-responsive">
      <table class="table custom-table">
        <thead>
          <tr>
            <th>书名</th>
            <th>热度</th>
            <th>评分</th>
            <th>避坑指数</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="book in books" :key="book.book_id" class="warning-row">
            <td class="book-title">{{ book.title }}</td>
            <td class="heat-value">{{ book.heat }}</td>
            <td class="score-value">{{ book.score }}</td>
            <td>
              <span class="badge warning">高热低分</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '../api';

const books = ref([]);

const fetchBooks = async () => {
  try {
    const data = await api.get('/reader/high-heat-low-score');
    books.value = data.slice(0, 10); // Show top 10 warnings
  } catch (error) {
    console.error("Failed to fetch high heat low score data", error);
  }
};

onMounted(() => {
  fetchBooks();
});
</script>

<style scoped>
.trap-list-container {
  height: 100%;
  overflow-y: auto;
  padding: 10px;
}

.custom-table {
  width: 100%;
  color: #ddd;
}

.custom-table th {
  text-align: left;
  padding: 10px;
  color: #9ca3af;
  border-bottom: 1px solid #374151;
}

.custom-table td {
  padding: 10px;
  border-bottom: 1px solid #1f2937;
}

.book-title {
  color: #fff;
}

.heat-value {
  color: #f59e0b;
}

.score-value {
  color: #ef4444;
  font-weight: bold;
}

.badge.warning {
  background: rgba(239, 68, 68, 0.2);
  color: #ef4444;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  border: 1px solid rgba(239, 68, 68, 0.5);
}
</style>
