# Nexus Agency — Project Showcase

A modern, responsive single-page application built with React and Vite that lets a creative agency display their portfolio and dynamically add new work  by adding an image URL and URL link to the project.

## Features

- **Project gallery** — grid of project cards with category badges and image previews
- **Add project form** — publish new projects to the live feed instantly (no page reload)
- **Real-time search** — filter projects by keyword (title or description)
- **Category filter** — one-click pill buttons to narrow by discipline
- **Responsive layout** — two-column sidebar layout on desktop, stacked on mobile
- **Graceful image fallback** — placeholder shown when an image URL is missing or broken
- **Unit tests** — three focused tests covering form submission, empty-field guard, and form reset

## Tech Stack

| Layer | Tool |
|-------|------|
| UI framework | React 19 |
| Build tool | Vite 8 |
| Styling | Tailwind CSS v4 |
| Testing | Vitest + React Testing Library |

## Project Structure

```
src/
├── components/
│   ├── Header.jsx            # Top nav bar with agency branding
│   ├── SearchBar.jsx         # Search input + category filter pills
│   ├── ProjectForm.jsx       # Controlled form for adding projects
│   ├── ProjectForm.test.jsx  # Unit tests for ProjectForm
│   ├── ProjectList.jsx       # Renders the project grid (or empty state)
│   └── ProjectCard.jsx       # Individual project card with image + details
├── App.jsx                   # Root component — state, filtering logic, layout
├── main.jsx                  # React DOM entry point
├── index.css                 # Tailwind import + base resets
└── setupTests.js             # Vitest global setup (jest-dom matchers)
```

## Component Tree & State

```
App  (state: projects, searchQuery, selectedCategory)
├── Header
├── Hero Banner
├── SearchBar        ← receives searchQuery + selectedCategory as props
├── ProjectList      ← receives filteredProjects (derived state)
│   └── ProjectCard  ← receives one project object
└── ProjectForm      ← calls onAddProject() to lift state up
```

State is owned at the `App` level (nearest common ancestor), following React's one-directional data flow.

## Getting Started

### Prerequisites

- Node.js 18+
- npm 9+

### Install

```bash
npm install
```

### Run dev server

```bash
npm run dev
```

Open `http://localhost:5173` in your browser.

### Run tests

```bash
npm test
```

### Build for production

```bash
npm run build
```

## Usage

1. **Browse projects** — the landing page loads 6 seed projects on first render.
2. **Search** — type in the search bar to instantly filter by title or description.
3. **Filter by category** — click a pill (Web Development, Branding, UI/UX Design, Mobile Apps) to narrow the view. Click "All" to reset.
4. **Add a project** — fill in the sidebar form (Title and Description are required) and click **Publish Project**. The new card appears at the top of the grid immediately.

## Known Limitations

- Data is in-memory only — refreshing the page resets all dynamically added projects.
- No authentication — the add-project form is publicly accessible.
- Images are fetched from external URLs; if the URL is unreachable a placeholder is shown.
