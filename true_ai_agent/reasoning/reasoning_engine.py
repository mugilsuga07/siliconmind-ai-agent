"""
Reasoning Engine - The Brain of the TRUE AI Agent

This component can:
1. ANALYZE complex tasks and understand requirements
2. DECOMPOSE goals into manageable subtasks
3. SELECT appropriate strategies for execution
4. ADAPT approaches based on context and history

This follows the paradigm: "A system that can reason, decide, and act"
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import re

class TaskComplexity(Enum):
    """Levels of task complexity."""
    SIMPLE = "simple"           # Single tool, single step
    MODERATE = "moderate"       # Multiple tools, sequential
    COMPLEX = "complex"         # Multiple tools, parallel + sequential
    VERY_COMPLEX = "very_complex"  # Multiple tools, complex dependencies

class GoalType(Enum):
    """Types of goals the agent can handle."""
    DATA_COLLECTION = "data_collection"
    DATA_ANALYSIS = "data_analysis"
    RESEARCH = "research"
    REPORTING = "reporting"
    MONITORING = "monitoring"
    COMPARISON = "comparison"
    TREND_ANALYSIS = "trend_analysis"
    SENTIMENT_ANALYSIS = "sentiment_analysis"

class StrategyType(Enum):
    """Execution strategies the agent can choose from."""
    SEQUENTIAL = "sequential"           # Execute tools one after another
    PARALLEL = "parallel"              # Execute tools simultaneously
    PIPELINE = "pipeline"              # Chain tools with data flow
    HYBRID = "hybrid"                  # Mix of parallel and sequential
    ADAPTIVE = "adaptive"              # Change strategy based on results

@dataclass
class SubTask:
    """A subtask that needs to be accomplished."""
    id: str
    name: str
    description: str
    required_capabilities: List[str]
    dependencies: List[str]  # IDs of tasks this depends on
    estimated_duration: float
    priority: int
    can_parallelize: bool

@dataclass
class TaskAnalysis:
    """Analysis of a user request."""
    description: str
    complexity_level: TaskComplexity
    goal_type: GoalType
    required_capabilities: List[str]
    estimated_steps: int
    confidence: float
    context_hints: Dict[str, Any]

@dataclass
class ExecutionStrategy:
    """Strategy for executing a set of subtasks."""
    name: str
    description: str
    strategy_type: StrategyType
    tool_selection_approach: str
    execution_order: str
    failure_handling: str
    optimization_goals: List[str]

class ReasoningEngine:
    """
    The reasoning brain of the TRUE AI Agent.
    
    This engine can:
    - Understand complex, multi-step requests
    - Break them down into manageable pieces
    - Choose the best execution strategy
    - Adapt approaches based on context
    """
    
    def __init__(self):
        # Task patterns for understanding user requests
        self.task_patterns = {
            'research': {
                'patterns': [
                    r'summarize.*papers.*on\s+(\w+)',
                    r'find.*research.*about\s+(\w+)',
                    r'analyze.*studies.*on\s+(\w+)',
                    r'what.*research.*exists.*on\s+(\w+)'
                ],
                'goal_type': GoalType.RESEARCH,
                'complexity': TaskComplexity.COMPLEX,
                'capabilities': ['data_collection', 'data_analysis', 'summarization']
            },
            'data_collection': {
                'patterns': [
                    r'collect.*data.*from\s+(\w+)',
                    r'gather.*information.*about\s+(\w+)',
                    r'find.*news.*about\s+(\w+)',
                    r'get.*latest.*on\s+(\w+)'
                ],
                'goal_type': GoalType.DATA_COLLECTION,
                'complexity': TaskComplexity.MODERATE,
                'capabilities': ['data_collection', 'data_filtering']
            },
            'analysis': {
                'patterns': [
                    r'analyze.*sentiment.*of\s+(\w+)',
                    r'compare.*(\w+).*and\s+(\w+)',
                    r'identify.*trends.*in\s+(\w+)',
                    r'what.*are.*the.*trends.*in\s+(\w+)'
                ],
                'goal_type': GoalType.DATA_ANALYSIS,
                'complexity': TaskComplexity.COMPLEX,
                'capabilities': ['data_collection', 'data_analysis', 'trend_detection']
            },
            'monitoring': {
                'patterns': [
                    r'monitor.*(\w+).*developments',
                    r'track.*(\w+).*progress',
                    r'watch.*(\w+).*announcements',
                    r'follow.*(\w+).*news'
                ],
                'goal_type': GoalType.MONITORING,
                'complexity': TaskComplexity.MODERATE,
                'capabilities': ['data_collection', 'data_filtering', 'alerting']
            }
        }
        
        # Strategy selection logic
        self.strategy_rules = {
            TaskComplexity.SIMPLE: StrategyType.SEQUENTIAL,
            TaskComplexity.MODERATE: StrategyType.PIPELINE,
            TaskComplexity.COMPLEX: StrategyType.HYBRID,
            TaskComplexity.VERY_COMPLEX: StrategyType.ADAPTIVE
        }
    
    async def analyze_task(self, user_request: str, context: Optional[Dict[str, Any]] = None) -> TaskAnalysis:
        """
        Analyze a user request to understand what needs to be accomplished.
        
        This demonstrates REASONING capability:
        - Understands natural language
        - Identifies task complexity
        - Determines required capabilities
        - Provides confidence assessment
        """
        print(f"   Analyzing request: '{user_request}'")
        
        # Normalize request
        normalized_request = user_request.lower().strip()
        
        # Find matching task pattern
        best_match = None
        best_confidence = 0.0
        
        for task_type, pattern_info in self.task_patterns.items():
            patterns = pattern_info['patterns']
            
            for pattern in patterns:
                match = re.search(pattern, normalized_request)
                if match:
                    confidence = self._calculate_pattern_confidence(normalized_request, pattern, match)
                    
                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_match = {
                            'type': task_type,
                            'pattern_info': pattern_info,
                            'match': match
                        }
        
        # If no pattern matches, infer from keywords
        if not best_match:
            best_match = self._infer_task_from_keywords(normalized_request)
            best_confidence = 0.6  # Lower confidence for inferred tasks
        
        # Extract task information
        task_type = best_match['type']
        pattern_info = best_match['pattern_info']
        
        # Analyze complexity and requirements
        complexity = pattern_info['complexity']
        goal_type = pattern_info['goal_type']
        capabilities = pattern_info['capabilities']
        
        # Estimate number of steps based on complexity
        estimated_steps = self._estimate_steps(complexity)
        
        # Create task analysis
        task_analysis = TaskAnalysis(
            description=self._generate_task_description(user_request, task_type),
            complexity_level=complexity,
            goal_type=goal_type,
            required_capabilities=capabilities,
            estimated_steps=estimated_steps,
            confidence=best_confidence,
            context_hints=self._extract_context_hints(user_request, context)
        )
        
        print(f"   Task analysis completed:")
        print(f"     Type: {task_type}")
        print(f"     Complexity: {complexity.value}")
        print(f"     Capabilities: {', '.join(capabilities)}")
        print(f"     Estimated steps: {estimated_steps}")
        print(f"     Confidence: {best_confidence:.1%}")
        
        return task_analysis
    
    async def decompose_goal(self, task_analysis: TaskAnalysis) -> List[SubTask]:
        """
        Break down a complex goal into manageable subtasks.
        
        This demonstrates DECISION capability:
        - Understands task dependencies
        - Creates logical execution order
        - Identifies parallelization opportunities
        """
        print(f"   Decomposing goal into subtasks...")
        
        subtasks = []
        
        if task_analysis.goal_type == GoalType.RESEARCH:
            subtasks = self._decompose_research_task(task_analysis)
        elif task_analysis.goal_type == GoalType.DATA_COLLECTION:
            subtasks = self._decompose_data_collection_task(task_analysis)
        elif task_analysis.goal_type == GoalType.DATA_ANALYSIS:
            subtasks = self._decompose_analysis_task(task_analysis)
        elif task_analysis.goal_type == GoalType.MONITORING:
            subtasks = self._decompose_monitoring_task(task_analysis)
        else:
            subtasks = self._decompose_general_task(task_analysis)
        
        print(f"   Created {len(subtasks)} subtasks:")
        for i, subtask in enumerate(subtasks, 1):
            print(f"     {i}. {subtask.name} (Priority: {subtask.priority})")
        
        return subtasks
    
    async def select_strategy(self, subtasks: List[SubTask], context: Optional[Dict[str, Any]] = None) -> ExecutionStrategy:
        """
        Select the best execution strategy for the given subtasks.
        
        This demonstrates DECISION capability:
        - Chooses appropriate execution approach
        - Considers task dependencies
        - Optimizes for efficiency
        """
        print(f"   Selecting execution strategy...")
        
        # Determine strategy type based on complexity
        complexity = self._assess_subtasks_complexity(subtasks)
        strategy_type = self.strategy_rules.get(complexity, StrategyType.HYBRID)
        
        # Create strategy based on type
        if strategy_type == StrategyType.SEQUENTIAL:
            strategy = self._create_sequential_strategy(subtasks)
        elif strategy_type == StrategyType.PIPELINE:
            strategy = self._create_pipeline_strategy(subtasks)
        elif strategy_type == StrategyType.HYBRID:
            strategy = self._create_hybrid_strategy(subtasks)
        elif strategy_type == StrategyType.ADAPTIVE:
            strategy = self._create_adaptive_strategy(subtasks)
        else:
            strategy = self._create_sequential_strategy(subtasks)
        
        print(f"   Strategy selected: {strategy.name}")
        print(f"   Approach: {strategy.description}")
        
        return strategy
    
    def _calculate_pattern_confidence(self, request: str, pattern: str, match) -> float:
        """Calculate confidence score for pattern match."""
        # Base confidence from pattern specificity
        base_confidence = min(len(pattern) / 50, 1.0)
        
        # Bonus for covering more of the request
        coverage = len(match.group(0)) / len(request)
        coverage_bonus = coverage * 0.3
        
        # Bonus for specific keywords
        keyword_bonus = 0.0
        if any(word in request.lower() for word in ['research', 'papers', 'analysis', 'compare']):
            keyword_bonus += 0.2
        
        total_confidence = min(base_confidence + coverage_bonus + keyword_bonus, 1.0)
        return total_confidence
    
    def _infer_task_from_keywords(self, request: str) -> Dict[str, Any]:
        """Infer task type from keywords when no pattern matches."""
        request_lower = request.lower()
        
        if any(word in request_lower for word in ['research', 'papers', 'studies']):
            return {
                'type': 'research',
                'pattern_info': self.task_patterns['research']
            }
        elif any(word in request_lower for word in ['collect', 'gather', 'find']):
            return {
                'type': 'data_collection',
                'pattern_info': self.task_patterns['data_collection']
            }
        elif any(word in request_lower for word in ['analyze', 'compare', 'trends']):
            return {
                'type': 'analysis',
                'pattern_info': self.task_patterns['analysis']
            }
        else:
            return {
                'type': 'data_collection',
                'pattern_info': self.task_patterns['data_collection']
            }
    
    def _estimate_steps(self, complexity: TaskComplexity) -> int:
        """Estimate number of execution steps based on complexity."""
        if complexity == TaskComplexity.SIMPLE:
            return 1
        elif complexity == TaskComplexity.MODERATE:
            return 3
        elif complexity == TaskComplexity.COMPLEX:
            return 5
        else:
            return 7
    
    def _extract_context_hints(self, request: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract context hints from the request and context."""
        hints = {}
        
        # Extract time references
        if 'recent' in request.lower() or 'latest' in request.lower():
            hints['time_period'] = 'recent'
        elif 'last week' in request.lower():
            hints['time_period'] = 'last_week'
        elif 'last month' in request.lower():
            hints['time_period'] = 'last_month'
        
        # Extract quantity references
        if '10' in request or 'ten' in request.lower():
            hints['quantity'] = 10
        elif '5' in request or 'five' in request.lower():
            hints['quantity'] = 5
        
        # Extract comparison indicators
        if 'compare' in request.lower() or 'vs' in request.lower():
            hints['comparison'] = True
        
        return hints
    
    def _decompose_research_task(self, task_analysis: TaskAnalysis) -> List[SubTask]:
        """Decompose a research task into subtasks."""
        return [
            SubTask(
                id="collect_1",
                name="Collect Data from Sources",
                description="Collect research data from company websites and sources",
                required_capabilities=["data_collection", "web_scraping"],
                dependencies=[],
                estimated_duration=2.0,
                priority=1,
                can_parallelize=True
            ),
            SubTask(
                id="filter_1",
                name="Filter by Relevance and Date",
                description="Filter search results by relevance and publication date",
                required_capabilities=["data_filtering", "date_processing"],
                dependencies=["search_1"],
                estimated_duration=1.0,
                priority=2,
                can_parallelize=False
            ),
            SubTask(
                id="extract_1",
                name="Extract Key Information",
                description="Extract key information from selected papers",
                required_capabilities=["text_extraction", "data_processing"],
                dependencies=["filter_1"],
                estimated_duration=3.0,
                priority=3,
                can_parallelize=True
            ),
            SubTask(
                id="summarize_1",
                name="Generate Summary",
                description="Generate a comprehensive summary of the research",
                required_capabilities=["summarization", "report_generation"],
                dependencies=["extract_1"],
                estimated_duration=2.0,
                priority=4,
                can_parallelize=False
            )
        ]
    
    def _decompose_data_collection_task(self, task_analysis: TaskAnalysis) -> List[SubTask]:
        """Decompose a data collection task into subtasks."""
        return [
            SubTask(
                id="collect_1",
                name="Collect Data from Sources",
                description="Collect data from multiple sources",
                required_capabilities=["data_collection", "web_scraping"],
                dependencies=[],
                estimated_duration=2.0,
                priority=1,
                can_parallelize=True
            ),
            SubTask(
                id="validate_1",
                name="Validate Collected Data",
                description="Validate and clean collected data",
                required_capabilities=["data_validation", "data_cleaning"],
                dependencies=["collect_1"],
                estimated_duration=1.0,
                priority=2,
                can_parallelize=False
            )
        ]
    
    def _decompose_analysis_task(self, task_analysis: TaskAnalysis) -> List[SubTask]:
        """Decompose a data analysis task into subtasks."""
        return [
            SubTask(
                id="collect_2",
                name="Collect Data for Analysis",
                description="Collect data needed for analysis",
                required_capabilities=["data_collection"],
                dependencies=[],
                estimated_duration=2.0,
                priority=1,
                can_parallelize=True
            ),
            SubTask(
                id="analyze_1",
                name="Perform Analysis",
                description="Perform the requested analysis",
                required_capabilities=["data_analysis", "trend_detection"],
                dependencies=["collect_2"],
                estimated_duration=3.0,
                priority=2,
                can_parallelize=False
            ),
            SubTask(
                id="report_1",
                name="Generate Analysis Report",
                description="Generate a report of the analysis results",
                required_capabilities=["report_generation", "visualization"],
                dependencies=["analyze_1"],
                estimated_duration=2.0,
                priority=3,
                can_parallelize=False
            )
        ]
    
    def _decompose_monitoring_task(self, task_analysis: TaskAnalysis) -> List[SubTask]:
        """Decompose a monitoring task into subtasks."""
        return [
            SubTask(
                id="collect_3",
                name="Collect Current Data",
                description="Collect current data for monitoring",
                required_capabilities=["data_collection"],
                dependencies=[],
                estimated_duration=1.0,
                priority=1,
                can_parallelize=True
            ),
            SubTask(
                id="compare_1",
                name="Compare with Baseline",
                description="Compare current data with baseline or previous data",
                required_capabilities=["data_comparison", "trend_analysis"],
                dependencies=["collect_3"],
                estimated_duration=2.0,
                priority=2,
                can_parallelize=False
            ),
            SubTask(
                id="alert_1",
                name="Generate Alerts",
                description="Generate alerts for significant changes",
                required_capabilities=["alerting", "notification"],
                dependencies=["compare_1"],
                estimated_duration=1.0,
                priority=3,
                can_parallelize=False
            )
        ]
    
    def _decompose_general_task(self, task_analysis: TaskAnalysis) -> List[SubTask]:
        """Decompose a general task into subtasks."""
        return [
            SubTask(
                id="general_1",
                name="Execute General Task",
                description="Execute the requested task using available tools",
                required_capabilities=task_analysis.required_capabilities,
                dependencies=[],
                estimated_duration=2.0,
                priority=1,
                can_parallelize=False
            )
        ]
    
    def _assess_subtasks_complexity(self, subtasks: List[SubTask]) -> TaskComplexity:
        """Assess the complexity of a set of subtasks."""
        if len(subtasks) == 1:
            return TaskComplexity.SIMPLE
        elif len(subtasks) <= 3:
            return TaskComplexity.MODERATE
        elif len(subtasks) <= 5:
            return TaskComplexity.COMPLEX
        else:
            return TaskComplexity.VERY_COMPLEX
    
    def _create_sequential_strategy(self, subtasks: List[SubTask]) -> ExecutionStrategy:
        """Create a sequential execution strategy."""
        return ExecutionStrategy(
            name="Sequential Execution",
            description="Execute subtasks one after another in dependency order",
            strategy_type=StrategyType.SEQUENTIAL,
            tool_selection_approach="Select best tool for each subtask",
            execution_order="Dependency-based sequential",
            failure_handling="Stop on first failure",
            optimization_goals=["reliability", "simplicity"]
        )
    
    def _create_pipeline_strategy(self, subtasks: List[SubTask]) -> ExecutionStrategy:
        """Create a pipeline execution strategy."""
        return ExecutionStrategy(
            name="Pipeline Execution",
            description="Execute subtasks in pipeline with data flow between them",
            strategy_type=StrategyType.PIPELINE,
            tool_selection_approach="Select tools that can work in sequence",
            execution_order="Data-flow pipeline",
            failure_handling="Retry failed steps with fallback tools",
            optimization_goals=["efficiency", "data_flow"]
        )
    
    def _create_hybrid_strategy(self, subtasks: List[SubTask]) -> ExecutionStrategy:
        """Create a hybrid execution strategy."""
        return ExecutionStrategy(
            name="Hybrid Execution",
            description="Mix of parallel and sequential execution based on dependencies",
            strategy_type=StrategyType.HYBRID,
            tool_selection_approach="Select tools considering parallelization opportunities",
            execution_order="Parallel where possible, sequential where needed",
            failure_handling="Adaptive failure handling with multiple fallback options",
            optimization_goals=["speed", "efficiency", "reliability"]
        )
    
    def _create_adaptive_strategy(self, subtasks: List[SubTask]) -> ExecutionStrategy:
        """Create an adaptive execution strategy."""
        return ExecutionStrategy(
            name="Adaptive Execution",
            description="Dynamically adapt execution strategy based on results and failures",
            strategy_type=StrategyType.ADAPTIVE,
            tool_selection_approach="Dynamic tool selection based on execution results",
            execution_order="Adaptive based on real-time feedback",
            failure_handling="Intelligent failure recovery with strategy adaptation",
            optimization_goals=["adaptability", "success_rate", "efficiency"]
        )
    
    def _generate_task_description(self, request: str, task_type: str) -> str:
        """Generate a human-readable task description."""
        if task_type == 'research':
            return f"Research task: {request}"
        elif task_type == 'data_collection':
            return f"Data collection task: {request}"
        elif task_type == 'analysis':
            return f"Data analysis task: {request}"
        elif task_type == 'monitoring':
            return f"Monitoring task: {request}"
        else:
            return f"General task: {request}"
