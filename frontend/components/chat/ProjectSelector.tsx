'use client';

import React from 'react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';

interface ProjectSelectorProps {
  projects: Array<{ id: string; name: string; description?: string }>;
  onSelect: (projectId: string) => void;
  className?: string;
}

export function ProjectSelector({ projects, onSelect, className }: ProjectSelectorProps) {
  return (
    <Card className={`p-4 ${className}`}>
      <h3 className="text-lg font-semibold mb-3">Select a Project</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {projects.map((project) => (
          <Button
            key={project.id}
            variant="outline"
            className="h-auto p-4 flex flex-col items-start"
            onClick={() => onSelect(project.id)}
          >
            <span className="font-semibold">{project.name}</span>
            {project.description && (
              <span className="text-sm text-gray-500 mt-1">{project.description}</span>
            )}
          </Button>
        ))}
      </div>
    </Card>
  );
}
