import React, { useState } from 'react';
import Header from './components/Header';
import SearchBar from './components/SearchBar';
import ProjectForm from './components/ProjectForm';
import ProjectList from './components/ProjectList';

const INITIAL_PROJECTS = [
  {
    id: 1,
    title: "E-Commerce Platform",
    category: "Web Development",
    description: "A high-performance modern store featuring rapid server response times, a seamless checkout flow, and real-time inventory management.",
    image: "https://images.unsplash.com/photo-1661956602116-aa6865609028?w=600&h=400&fit=crop",
    link: "https://example.com",
  },
  {
    id: 2,
    title: "Avant-Garde Brand Identity",
    category: "Branding",
    description: "Complete visual ecosystem, typography rules, and brand strategy overhaul for a sustainable fashion label targeting Gen Z consumers.",
    image: "https://images.unsplash.com/photo-1634942537034-2531766767d1?w=600&h=400&fit=crop",
    link: "https://example.com",
  },
  {
    id: 3,
    title: "FinTrack Mobile App",
    category: "Mobile Apps",
    description: "A cross-platform personal finance app with AI-driven spending insights, budgeting tools, and bank-level security.",
    image: "https://images.unsplash.com/photo-1579621970588-a35d0e7ab9b6?w=600&h=400&fit=crop",
    link: "https://example.com",
  },
  {
    id: 4,
    title: "SaaS Dashboard Redesign",
    category: "UI/UX Design",
    description: "End-to-end redesign of a B2B analytics dashboard — improved task completion rates by 42% through user-centered research and prototyping.",
    image: "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=600&h=400&fit=crop",
    link: "https://example.com",
  },
  {
    id: 5,
    title: "Real Estate Web Portal",
    category: "Web Development",
    description: "A full-stack property listing platform with map-based search, virtual tour integration, and mortgage calculator tooling.",
    image: "https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=600&h=400&fit=crop",
    link: "https://example.com",
  },
  {
    id: 6,
    title: "Wellness Brand Launch",
    category: "Branding",
    description: "Brand creation from zero for a health-tech startup — naming, logo system, packaging design, and digital style guide.",
    image: "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=600&h=400&fit=crop",
    link: "https://example.com",
  },
];

export default function App() {
  const [projects, setProjects] = useState(INITIAL_PROJECTS);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');

  const handleAddProject = (newProject) => {
    setProjects(prev => [newProject, ...prev]);
  };

  const filteredProjects = projects.filter(project => {
    const q = searchQuery.toLowerCase();
    const matchesSearch =
      project.title.toLowerCase().includes(q) ||
      project.description.toLowerCase().includes(q);
    const matchesCategory =
      selectedCategory === 'All' || project.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  return (
    <div className="min-h-screen bg-gray-50 text-gray-900 font-sans">
      <Header />

      {/* Hero Banner */}
      <section className="bg-indigo-600 text-white py-16 px-4">
        <div className="max-w-7xl mx-auto sm:px-6 lg:px-8">
          <p className="text-indigo-300 text-xs uppercase tracking-widest font-semibold mb-3">Creative Portfolio</p>
          <h2 className="text-4xl sm:text-5xl font-black leading-tight mb-4">
            Work that moves<br />the world forward.
          </h2>
          <p className="text-indigo-200 text-lg max-w-xl">
            Browse our curated collection of digital experiences, brand identities, and product designs.
          </p>
          <div className="mt-6 flex gap-3 text-sm font-semibold">
            <span className="bg-white/10 border border-white/20 rounded-full px-4 py-1.5">{projects.length} Projects</span>
            <span className="bg-white/10 border border-white/20 rounded-full px-4 py-1.5">4 Disciplines</span>
          </div>
        </div>
      </section>

      <main id="projects" className="max-w-7xl mx-auto px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

          {/* Project Feed */}
          <div className="lg:col-span-2 space-y-6">
            <SearchBar
              searchQuery={searchQuery}
              setSearchQuery={setSearchQuery}
              selectedCategory={selectedCategory}
              setSelectedCategory={setSelectedCategory}
            />
            <ProjectList projects={filteredProjects} />
          </div>

          {/* Add Project Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 sticky top-6">
              <h2 className="text-xl font-bold mb-1 text-gray-800">Add New Project</h2>
              <p className="text-xs text-gray-400 mb-4">Fill in the details to publish to the showcase.</p>
              <ProjectForm onAddProject={handleAddProject} />
            </div>
          </div>

        </div>
      </main>

      <footer className="border-t border-gray-100 mt-16 py-8 text-center text-xs text-gray-400">
        &copy; {new Date().getFullYear()} Nexus Agency. All rights reserved.
      </footer>
    </div>
  );
}
