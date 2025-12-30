'use client';

import React from 'react';
import { Citation } from './Citation';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Bot, User, AlertCircle, FileText } from 'lucide-react';

interface MessageProps {
  message: {
    id: string;
    content: string;
    role: 'user' | 'assistant';
    timestamp: Date;
    sender?: string;
    citations?: Array<{ path: string; anchor: string }>;
    confidence?: string;
    project?: string;
    projectOptions?: Array<{ id: string; name: string }>;
    requiresAction?: boolean;
    isError?: boolean;
    isStreaming?: boolean;
  };
  onProjectSelect?: (projectId: string) => void;
}

export function Message({ message, onProjectSelect }: MessageProps) {
  const isAssistant = message.role === 'assistant';
  
  const getConfidenceColor = (confidence?: string) => {
    switch (confidence?.toLowerCase()) {
      case 'verified': return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200';
      case 'directional': return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200';
      case 'assumption': return 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200';
      default: return 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200';
    }
  };
  
  const formatTime = (date: Date) => {
    return new Intl.DateTimeFormat('en-US', {
      hour: '2-digit',
      minute: '2-digit'
    }).format(date);
  };
  
  return (
    <div className={`flex ${isAssistant ? 'justify-start' : 'justify-end'} mb-4`}>
      <Card className={`max-w-3xl ${isAssistant ? 'bg-blue-50 dark:bg-blue-900/20' : 'bg-white dark:bg-gray-800'}`}>
        <div className="p-4">
          {/* Header */}
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2">
              <div className={`p-1 rounded ${isAssistant ? 'bg-blue-100 dark:bg-blue-800' : 'bg-gray-100 dark:bg-gray-700'}`}>
                {isAssistant ? (
                  <Bot className="h-4 w-4 text-blue-600 dark:text-blue-300" />
                ) : (
                  <User className="h-4 w-4 text-gray-600 dark:text-gray-300" />
                )}
              </div>
              <span className="text-sm font-medium text-gray-900 dark:text-gray-100">
                {isAssistant ? 'Investor Assistant' : message.sender || 'You'}
              </span>
              
              {message.project && (
                <span className="px-2 py-1 text-xs bg-gray-200 dark:bg-gray-700 rounded">
                  {message.project}
                </span>
              )}
            </div>
            
            <span className="text-xs text-gray-500">
              {formatTime(message.timestamp)}
            </span>
          </div>
          
          {/* Content */}
          <div className="prose dark:prose-invert max-w-none">
            {message.isError ? (
              <div className="flex items-center text-red-600 dark:text-red-400">
                <AlertCircle className="h-4 w-4 mr-2" />
                <p className="text-red-600 dark:text-red-400">{message.content}</p>
              </div>
            ) : message.isStreaming ? (
              <div className="space-y-2">
                <p className="text-gray-900 dark:text-gray-100">{message.content}</p>
                <div className="flex space-x-1">
                  <div className="h-2 w-2 animate-bounce rounded-full bg-gray-400"></div>
                  <div className="h-2 w-2 animate-bounce rounded-full bg-gray-400" style={{ animationDelay: '150ms' }}></div>
                  <div className="h-2 w-2 animate-bounce rounded-full bg-gray-400" style={{ animationDelay: '300ms' }}></div>
                </div>
              </div>
            ) : (
              <div className="space-y-3">
                <p className="text-gray-900 dark:text-gray-100">{message.content}</p>
                
                {/* Project Selection Prompt */}
                {message.requiresAction && message.projectOptions && onProjectSelect && (
                  <div className="mt-4 p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
                    <p className="text-sm font-medium mb-2 text-gray-900 dark:text-gray-100">Select a project:</p>
                    <div className="flex flex-wrap gap-2">
                      {message.projectOptions.map((project) => (
                        <Button
                          key={project.id}
                          variant="outline"
                          size="sm"
                          onClick={() => onProjectSelect(project.id)}
                        >
                          {project.name}
                        </Button>
                      ))}
                    </div>
                  </div>
                )}
                
                {/* Citations */}
                {message.citations && message.citations.length > 0 && (
                  <div className="mt-4 pt-3 border-t border-gray-200 dark:border-gray-700">
                    <div className="flex items-center text-sm font-medium mb-2 text-gray-900 dark:text-gray-100">
                      <FileText className="h-4 w-4 mr-2" />
                      Sources
                    </div>
                    <div className="space-y-1">
                      {message.citations.map((citation, idx) => (
                        <Citation
                          key={idx}
                          path={citation.path}
                          anchor={citation.anchor}
                        />
                      ))}
                    </div>
                  </div>
                )}
                
                {/* Confidence */}
                {message.confidence && (
                  <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium text-gray-900 dark:text-gray-100">Confidence:</span>
                      <span className={`px-2 py-1 text-xs rounded ${getConfidenceColor(message.confidence)}`}>
                        {message.confidence}
                      </span>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </Card>
    </div>
  );
}
