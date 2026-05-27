import React from 'react';

const FALLBACK_IMAGE = 'https://placehold.co/600x400/e2e8f0/94a3b8?text=Project+Preview';

export default function ProjectCard({ project }) {
  return (
    <div className="bg-white rounded-xl overflow-hidden shadow-sm border border-gray-100 hover:shadow-md transition flex flex-col h-full">
      <div className="h-48 overflow-hidden bg-gray-100 relative">
        <img
          src={project.image || FALLBACK_IMAGE}
          alt={project.title}
          className="w-full h-full object-cover"
          onError={(e) => { e.target.src = FALLBACK_IMAGE; }}
        />
        <span className="absolute top-3 left-3 bg-white/90 backdrop-blur-sm text-indigo-600 text-[10px] uppercase tracking-wider font-extrabold px-2.5 py-1 rounded-full shadow-sm">
          {project.category}
        </span>
      </div>
      <div className="p-5 flex flex-col flex-grow">
        <h3 className="font-bold text-lg text-gray-800 leading-snug mb-2">{project.title}</h3>
        <p className="text-gray-500 text-sm line-clamp-3 mb-4 flex-grow">{project.description}</p>
        {project.link && (
          <a
            href={project.link}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center text-xs font-bold text-indigo-600 hover:text-indigo-800 transition tracking-wide uppercase mt-auto"
          >
            Launch Case Study &rarr;
          </a>
        )}
      </div>
    </div>
  );
}
