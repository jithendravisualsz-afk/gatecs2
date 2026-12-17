import React from 'react';
import {
  Sigma,
  Cpu,
  HardDrive,
  Code2,
  GitBranch,
  Workflow,
  FileCode2,
  Layers,
  Database,
  Network,
  Sparkles,
  BookOpen,
} from 'lucide-react';

const ICON_MAP = {
  Sigma,
  Cpu,
  HardDrive,
  Code2,
  GitBranch,
  Workflow,
  FileCode2,
  Layers,
  Database,
  Network,
  Sparkles,
};

export function SubjectIcon({ name, className = 'w-4 h-4' }) {
  const Icon = ICON_MAP[name] || BookOpen;
  return <Icon className={className} />;
}
