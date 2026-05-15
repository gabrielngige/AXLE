import React from 'react';

export default function Header() {
  return (
    <header className="bg-white border-b border-gray-100 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8 flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-black tracking-tight text-indigo-600">NEXUS // AGENCY</h1>
          <p className="text-xs text-gray-400 uppercase tracking-widest mt-0.5">Project Showcase Hub</p>
        </div>
        <nav className="hidden sm:flex space-x-6 text-sm font-medium text-gray-500">
          <a href="#projects" className="hover:text-indigo-600 transition">Showcase</a>
          <a href="#about" className="hover:text-indigo-600 transition">Agency Profile</a>
        </nav>
      </div>
    </header>
  );
}