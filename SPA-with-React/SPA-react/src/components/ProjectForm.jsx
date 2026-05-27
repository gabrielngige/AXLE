import React, { useState } from 'react';

const FALLBACK_IMAGE = 'https://placehold.co/600x400/e2e8f0/94a3b8?text=Project+Preview';

const CATEGORIES = ['Web Development', 'Branding', 'UI/UX Design', 'Mobile Apps'];

const EMPTY_FORM = {
  title: '',
  category: 'Web Development',
  description: '',
  image: '',
  link: '',
};

export default function ProjectForm({ onAddProject }) {
  const [formData, setFormData] = useState(EMPTY_FORM);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!formData.title.trim() || !formData.description.trim()) return;

    onAddProject({
      ...formData,
      id: Date.now(),
      image: formData.image.trim() !== '' ? formData.image : FALLBACK_IMAGE,
    });

    setFormData(EMPTY_FORM);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="title" className="block text-xs font-bold text-gray-600 uppercase mb-1">Project Title *</label>
        <input
          id="title"
          required
          type="text"
          name="title"
          value={formData.title}
          onChange={handleChange}
          className="w-full p-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
        />
      </div>
      <div>
        <label htmlFor="category" className="block text-xs font-bold text-gray-600 uppercase mb-1">Category</label>
        <select
          id="category"
          name="category"
          value={formData.category}
          onChange={handleChange}
          className="w-full p-2 border border-gray-200 rounded-lg text-sm bg-white focus:ring-2 focus:ring-indigo-500 outline-none"
        >
          {CATEGORIES.map(cat => <option key={cat}>{cat}</option>)}
        </select>
      </div>
      <div>
        <label htmlFor="image" className="block text-xs font-bold text-gray-600 uppercase mb-1">Image URL</label>
        <input
          id="image"
          type="url"
          name="image"
          placeholder="https://..."
          value={formData.image}
          onChange={handleChange}
          className="w-full p-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
        />
      </div>
      <div>
        <label htmlFor="link" className="block text-xs font-bold text-gray-600 uppercase mb-1">Project URL</label>
        <input
          id="link"
          type="url"
          name="link"
          placeholder="https://..."
          value={formData.link}
          onChange={handleChange}
          className="w-full p-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
        />
      </div>
      <div>
        <label htmlFor="description" className="block text-xs font-bold text-gray-600 uppercase mb-1">Description *</label>
        <textarea
          id="description"
          required
          name="description"
          rows="3"
          value={formData.description}
          onChange={handleChange}
          className="w-full p-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none resize-none"
        />
      </div>
      <button
        type="submit"
        className="w-full py-2.5 bg-indigo-600 text-white rounded-lg text-sm font-bold shadow hover:bg-indigo-700 transition"
      >
        Publish Project
      </button>
    </form>
  );
}
