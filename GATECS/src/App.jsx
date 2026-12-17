import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import { AppLayout } from './components/AppLayout';
import { DashboardPage } from './pages/DashboardPage';
import { SubjectSelectionPage } from './pages/SubjectSelectionPage';
import { SubjectsPage } from './pages/SubjectsPage';
import { TopicLearningPage } from './pages/TopicLearningPage';
import { PracticeExplorerPage } from './pages/PracticeExplorerPage';
import { RevisionPage } from './pages/RevisionPage';
import { ResourcesPage } from './pages/ResourcesPage';
import { LibraryPage } from './pages/LibraryPage';
import { SettingsPage } from './pages/SettingsPage';

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <AppLayout>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/subjects" element={<SubjectSelectionPage />} />
            <Route path="/subjects/:subjectId" element={<SubjectsPage />} />
            <Route path="/learn/:topicId" element={<TopicLearningPage />} />
            <Route path="/practice" element={<PracticeExplorerPage />} />
            <Route path="/revision" element={<RevisionPage />} />
            <Route path="/resources" element={<ResourcesPage />} />
            <Route path="/library" element={<LibraryPage defaultTab="topics" />} />
            <Route path="/bookmarks" element={<LibraryPage defaultTab="topics" />} />
            <Route path="/mistakes" element={<LibraryPage defaultTab="mistakes" />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </AppLayout>
      </BrowserRouter>
    </AppProvider>
  );
}
