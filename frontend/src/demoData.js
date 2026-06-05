export const demoMetrics = {
  retrieval_accuracy: 0.92,
  prediction_accuracy: 0.88,
  indexed_records: 10000,
  average_latency_ms: 740,
};

export const demoMemories = [
  {
    id: 'demo-1',
    user_id: 'demo-user',
    source: 'chat',
    text:
      'I have a Microsoft interview next Friday. Need to revise DSA, system design, and prepare two strong project explanations.',
    title: 'Microsoft interview next Friday',
    summary:
      'I have a Microsoft interview next Friday. Need to revise DSA, system design, and prepare two strong project explanations.',
    priority: 'high',
    due_date: '2026-06-05',
    entities: ['Microsoft', 'DSA'],
    tasks: ['revise DSA, system design, and prepare two strong project explanations'],
    tags: ['interview', 'learning'],
    created_at: '2026-06-02T09:30:00Z',
  },
  {
    id: 'demo-2',
    user_id: 'demo-user',
    source: 'note',
    text:
      'Project meeting on Monday for AI dashboard. Need to finish vector search metrics and deploy the prototype before the review.',
    title: 'Project meeting on Monday for AI dashboard',
    summary:
      'Project meeting on Monday for AI dashboard. Need to finish vector search metrics and deploy the prototype before the review.',
    priority: 'medium',
    due_date: '2026-06-08',
    entities: ['AI'],
    tasks: ['finish vector search metrics and deploy the prototype before the review'],
    tags: ['meeting', 'project', 'deadline'],
    created_at: '2026-06-02T09:25:00Z',
  },
  {
    id: 'demo-3',
    user_id: 'demo-user',
    source: 'email',
    text:
      'Oracle internship sync tomorrow is high priority. Prepare MR automation summary, productivity numbers, and Redwood UI workflow notes.',
    title: 'Oracle internship sync tomorrow',
    summary:
      'Oracle internship sync tomorrow is high priority. Prepare MR automation summary, productivity numbers, and Redwood UI workflow notes.',
    priority: 'high',
    due_date: '2026-06-03',
    entities: ['Oracle', 'Redwood UI'],
    tasks: ['MR automation summary, productivity numbers, and Redwood UI workflow notes'],
    tags: ['meeting', 'deadline'],
    created_at: '2026-06-02T09:20:00Z',
  },
];

export const demoPredictions = [
  {
    title: 'Generate interview preparation plan',
    reason: 'Microsoft interview is linked to DSA and system design preparation.',
    action: 'Create a four-day plan covering DSA, system design, resume stories, and one mock interview.',
    confidence: 0.92,
    memory_ids: ['demo-1'],
  },
  {
    title: 'Deadline risk detected',
    reason: 'Oracle sync is tomorrow and marked high priority.',
    action: 'Prepare the MR automation summary today and keep productivity numbers ready for review.',
    confidence: 0.9,
    memory_ids: ['demo-3'],
  },
  {
    title: 'Prepare meeting summary and follow-ups',
    reason: 'AI dashboard meeting has pending vector-search and deployment work.',
    action: 'Draft a meeting agenda with owners, expected metrics, and deployment blockers.',
    confidence: 0.84,
    memory_ids: ['demo-2'],
  },
];

export const demoGraph = {
  nodes: [
    { id: 'entity:microsoft', label: 'Microsoft', type: 'entity', weight: 1 },
    { id: 'entity:oracle', label: 'Oracle', type: 'entity', weight: 1 },
    { id: 'tag:interview', label: 'interview', type: 'tag', weight: 1 },
    { id: 'tag:meeting', label: 'meeting', type: 'tag', weight: 2 },
    { id: 'tag:project', label: 'project', type: 'tag', weight: 1 },
    { id: 'task:revise', label: 'revise DSA', type: 'task', weight: 1 },
  ],
  edges: [
    { source: 'entity:microsoft', target: 'memory:demo-1', relation: 'mentioned_in' },
    { source: 'memory:demo-1', target: 'tag:interview', relation: 'classified_as' },
    { source: 'entity:oracle', target: 'memory:demo-3', relation: 'mentioned_in' },
    { source: 'memory:demo-2', target: 'tag:project', relation: 'classified_as' },
  ],
};

export function makeLocalMemory(text, source) {
  const lowered = text.toLowerCase();
  const entities = ['Microsoft', 'Oracle', 'React', 'FastAPI', 'Neo4j', 'ChromaDB', 'AWS', 'DSA'].filter((entity) =>
    lowered.includes(entity.toLowerCase())
  );
  const tags = [
    lowered.includes('interview') ? 'interview' : null,
    lowered.includes('meeting') || lowered.includes('sync') ? 'meeting' : null,
    lowered.includes('project') || lowered.includes('deploy') ? 'project' : null,
    lowered.includes('deadline') || lowered.includes('tomorrow') ? 'deadline' : null,
  ].filter(Boolean);
  const taskMatch = text.match(/(?:need to|prepare|finish|revise|deploy|submit)\s+([^.!?]+)/i);

  return {
    id: `local-${Date.now()}`,
    user_id: 'demo-user',
    source,
    text,
    title: text.split(/[.!?]/)[0].slice(0, 72),
    summary: text.slice(0, 180),
    priority: lowered.includes('urgent') || lowered.includes('interview') || lowered.includes('tomorrow') ? 'high' : 'medium',
    due_date: lowered.includes('tomorrow') ? new Date(Date.now() + 86400000).toISOString().slice(0, 10) : null,
    entities,
    tasks: taskMatch ? [taskMatch[1].trim()] : [],
    tags: tags.length ? tags : ['general'],
    created_at: new Date().toISOString(),
  };
}

export function makeLocalGraph(memories) {
  const nodes = [];
  const edges = [];
  const addNode = (node) => {
    if (!nodes.some((item) => item.id === node.id)) {
      nodes.push(node);
    }
  };

  memories.forEach((memory) => {
    const memoryId = `memory:${memory.id}`;
    addNode({ id: memoryId, label: memory.title, type: 'memory', weight: 1 });
    memory.entities.forEach((entity) => {
      const entityId = `entity:${entity.toLowerCase()}`;
      addNode({ id: entityId, label: entity, type: 'entity', weight: 1 });
      edges.push({ source: entityId, target: memoryId, relation: 'mentioned_in' });
    });
    memory.tags.forEach((tag) => {
      const tagId = `tag:${tag}`;
      addNode({ id: tagId, label: tag, type: 'tag', weight: 1 });
      edges.push({ source: memoryId, target: tagId, relation: 'classified_as' });
    });
  });

  return { nodes, edges };
}

export function makeLocalPredictions(memories) {
  return memories
    .flatMap((memory) => {
      if (memory.tags.includes('interview')) {
        return [
          {
            title: 'Generate interview preparation plan',
            reason: `${memory.title} is connected to interview preparation.`,
            action: 'Create a plan with DSA, system design, resume stories, and one mock interview.',
            confidence: 0.9,
            memory_ids: [memory.id],
          },
        ];
      }
      if (memory.priority === 'high') {
        return [
          {
            title: 'High-priority follow-up',
            reason: `${memory.title} is marked high priority.`,
            action: 'Turn the memory into a dated task and review it before the next work block.',
            confidence: 0.82,
            memory_ids: [memory.id],
          },
        ];
      }
      return [];
    })
    .slice(0, 6);
}

export function makeLocalAnswer(query, memories) {
  const terms = query.toLowerCase().split(/\W+/).filter((term) => term.length > 2);
  const scored = memories
    .map((memory) => {
      const haystack = `${memory.title} ${memory.summary} ${memory.entities.join(' ')} ${memory.tags.join(' ')}`.toLowerCase();
      return {
        memory,
        score: terms.reduce((total, term) => total + (haystack.includes(term) ? 1 : 0), 0),
      };
    })
    .sort((left, right) => right.score - left.score);
  const best = scored[0]?.memory;

  if (!best || scored[0].score === 0) {
    return {
      answer: 'No strong memory match yet. Add a richer note or ask about a stored entity like Microsoft, Oracle, or dashboard.',
      retrieved: [],
      predictions: makeLocalPredictions(memories),
      graph_context: [],
    };
  }

  return {
    answer: `Best memory match: ${best.title}. Stored context: ${best.summary} ${
      best.tasks.length ? `Detected task: ${best.tasks[0]}.` : ''
    } Proactive recommendation: ${best.tags.includes('interview') ? 'create a focused interview preparation plan.' : 'schedule the next follow-up.'}`,
    retrieved: [{ memory: best, score: 0.78, matched_terms: terms.filter((term) => best.text.toLowerCase().includes(term)) }],
    predictions: makeLocalPredictions([best]),
    graph_context: best.entities.map((entity) => `${entity} is connected to this memory.`),
  };
}

