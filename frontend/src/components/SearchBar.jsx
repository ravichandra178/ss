import { useState } from 'react';
import { useApi } from '../api';

function SearchBar({ onSearch }) {
  const [query, setQuery] = useState('');
  const [filters, setFilters] = useState({
    genre: '',
    minRating: '',
    yearFrom: '',
    yearTo: '',
  });

  const handleSearch = (e) => {
    const value = e.target.value;
    setQuery(query + (query ? ' ' : '') + value);
    if (e.key === 'Enter') {
      handleSearchSubmit();
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearchSubmit();
    }
  };

  const handleSearchSubmit = () => {
    if (onSearch) {
      onSearch({
        query: query.trim(),
        filters,
      });
      setQuery('');
    }
  };

  return (
    <div className="search-bar">
      <input
        type="text"
        placeholder="Search movies, series, genres..."
        value={query}
        onKeyDown={handleKeyPress}
        onChange={handleSearch}
      />
      <button onClick={handleSearchSubmit}>Search</button>
      <div className="search-filters">
        <select onChange={(e) => setFilters({ ...e.target.value, genre: e.target.value })}>
          <option value="">All Genres</option>
          <option value="action">Action</option>
          <option value="comedy">Comedy</option>
          <option value="drama">Drama</option>
          <option value="documentary">Documentary</option>
          <option value="action">Action</option>
        </select>
        <select name="yearFrom" onChange={(e) => setFilters({ ...e.target.value, yearFrom: e.target.value })}>
          <option value="">Any Year</option>
          <option value="2020">2020</option>
          <option value="2021">2021</option>
          <option value="2022">2022</option>
          <option value="2023">2023</option>
          <option value="2024">2024</option>
        </select>
        <select name="yearTo" onChange={(e) => setFilters({ ...e.target.value, yearTo: e.target.value })}>
          <option value="">Any Year</option>
          <option value="2024">2024</option>
          <option value="2025">2025</option>
        </select>
      </div>
    </div>
  );
}

export default SearchBar;