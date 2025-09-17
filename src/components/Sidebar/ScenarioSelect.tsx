import React from 'react';
import { ScenarioSelectProps } from '../../types/components';
import './ScenarioSelect.css';

const ScenarioSelect: React.FC<ScenarioSelectProps> = ({ 
  scenarios, 
  selectedScenario, 
  onSelect 
}) => {
  const getDifficultyColor = (difficulty: string): string => {
    switch (difficulty) {
      case 'beginner':
        return '#4caf50';
      case 'intermediate':
        return '#ff9800';
      case 'advanced':
        return '#f44336';
      default:
        return '#999';
    }
  };

  const getDifficultyLabel = (difficulty: string): string => {
    switch (difficulty) {
      case 'beginner':
        return '初級';
      case 'intermediate':
        return '中級';
      case 'advanced':
        return '上級';
      default:
        return difficulty;
    }
  };

  return (
    <aside className="sidebar">
      <div className="sidebar-content">
        <div className="sidebar-header">
          <h3 className="sidebar-title">シナリオ選択</h3>
          <p className="sidebar-subtitle">学習したいシナリオを選択してください</p>
        </div>
        
        <div className="scenario-list">
          {scenarios.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">📋</div>
              <p className="empty-message">利用可能なシナリオがありません</p>
            </div>
          ) : (
            scenarios.map((scenario) => (
              <div
                key={scenario.id}
                className={`scenario-item ${
                  selectedScenario === scenario.id ? 'selected' : ''
                }`}
                onClick={() => onSelect(scenario.id)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    onSelect(scenario.id);
                  }
                }}
                aria-pressed={selectedScenario === scenario.id}
              >
                <div className="scenario-content">
                  <div className="scenario-header">
                    <h4 className="scenario-title">{scenario.title}</h4>
                    <span
                      className="scenario-difficulty"
                      style={{ backgroundColor: getDifficultyColor(scenario.difficulty) }}
                    >
                      {getDifficultyLabel(scenario.difficulty)}
                    </span>
                  </div>
                  
                  <p className="scenario-description">
                    {scenario.description}
                  </p>
                  
                  {selectedScenario === scenario.id && (
                    <div className="scenario-selected-indicator">
                      <svg 
                        className="check-icon" 
                        viewBox="0 0 24 24" 
                        width="16" 
                        height="16"
                        fill="currentColor"
                      >
                        <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>
                      </svg>
                      <span>選択済み</span>
                    </div>
                  )}
                </div>
                
                <div className="scenario-actions">
                  <button
                    className="scenario-button"
                    onClick={(e) => {
                      e.stopPropagation();
                      onSelect(scenario.id);
                    }}
                    disabled={selectedScenario === scenario.id}
                  >
                    {selectedScenario === scenario.id ? '開始済み' : '開始する'}
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
        
        {scenarios.length > 0 && (
          <div className="sidebar-footer">
            <div className="scenario-stats">
              <span className="stats-text">
                {scenarios.length}個のシナリオが利用可能
              </span>
            </div>
          </div>
        )}
      </div>
    </aside>
  );
};

export default ScenarioSelect;