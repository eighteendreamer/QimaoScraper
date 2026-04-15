<template>
  <div class="top-books-container">
    <div class="filter-bar">
      <select v-model="selectedCategory" @change="fetchBooks" class="category-select">
        <option value="">全部分类</option>
        <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
      </select>
    </div>
    
    <div class="table-responsive">
      <table class="table custom-table">
        <thead>
          <tr>
            <th>排名</th>
            <th>书名</th>
            <th>热度</th>
            <th>分类</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(book, index) in books" :key="book.book_id" :class="{'top-3': index < 3}">
            <td>
              <span class="rank-badge" :class="`rank-${index + 1}`">{{ index + 1 }}</span>
            </td>
            <td class="book-title">{{ book.title }}</td>
            <td class="heat-value">{{ book.current_heat }}</td>
            <td>{{ book.category }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '../api';

const categories = ref([]);
const selectedCategory = ref("");
const books = ref([]);

const fetchCategories = async () => {
  try {
    const data = await api.get('/reader/categories');
    categories.value = data;
  } catch (error) {
    console.error("Failed to fetch categories", error);
  }
};

const fetchBooks = async () => {
  try {
    const params = selectedCategory.value ? { category: selectedCategory.value } : {};
    const data = await api.get('/reader/top-books', { params });
    books.value = data;
  } catch (error) {
    console.error("Failed to fetch top books", error);
  }
};

onMounted(() => {
  fetchCategories();
  fetchBooks();
});
</script>

<style scoped>
.top-books-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 10px;
}

.filter-bar {
  margin-bottom: 15px;
}

.category-select {
  background: #1f2937;
  color: #fff;
  border: 1px solid #374151;
  padding: 5px 10px;
  border-radius: 4px;
  outline: none;
}

.custom-table {
  width: 100%;
  color: #ddd;
  border-collapse: separate;
  border-spacing: 0 5px;
}

.custom-table th {
  text-align: left;
  padding: 10px;
  color: #9ca3af;
  border-bottom: 1px solid #374151;
}

.custom-table td {
  padding: 10px;
  background: rgba(31, 41, 55, 0.5);
}

.custom-table tr:hover td {
  background: rgba(55, 65, 81, 0.8);
}

.rank-badge {
  display: inline-block;
  width: 24px;
  height: 24px;
  line-height: 24px;
  text-align: center;
  border-radius: 50%;
  background: #4b5563;
  color: #fff;
  font-size: 12px;
}

.rank-1 { background: #ef4444; }
.rank-2 { background: #f97316; }
.rank-3 { background: #eab308; }

.book-title {
  font-weight: 500;
  color: #fff;
}

.heat-value {
  color: #f59e0b;
  font-family: 'Courier New', monospace;
}
</style>
