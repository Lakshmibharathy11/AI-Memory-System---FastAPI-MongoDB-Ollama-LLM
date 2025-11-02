# Task Management System REST API

A REST API for managing tasks with categories and priority levels, built with Node.js, Express, and MongoDB.

## Features

- Complete CRUD operations for tasks
- Task validation with proper error handling
- Categories: Work, Personal, Shopping, Health, Other
- Priority levels: low, medium, high
- Status tracking: pending, in-progress, completed
- Automatic timestamps for creation and updates

## Installation

1. Install dependencies:
```bash
npm install
```

2. Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
```

3. Update the MongoDB connection string in `.env`:
```
MONGODB_URI=mongodb://localhost:27017/taskmanagement
```

4. Start the server:
```bash
npm start
```

For development with auto-restart:
```bash
npm run dev
```

## API Endpoints

### Base URL
```
http://localhost:5000/api/tasks
```

### Endpoints

#### GET /api/tasks
Retrieve all tasks
- **Response**: Array of task objects

#### GET /api/tasks/:id
Get a single task by ID
- **Response**: Task object or 404 if not found

#### POST /api/tasks
Create a new task
- **Body**:
```json
{
  "title": "Task title (required, max 100 chars)",
  "description": "Task description (optional)",
  "dueDate": "2024-12-31T23:59:59.000Z",
  "category": "Work|Personal|Shopping|Health|Other",
  "priority": "low|medium|high",
  "status": "pending|in-progress|completed"
}
```

#### PUT /api/tasks/:id
Update an existing task
- **Body**: Same as POST (all fields optional for update)

#### DELETE /api/tasks/:id
Delete a task
- **Response**: Success message

## Task Schema

```javascript
{
  title: String (required, max 100 chars),
  description: String (optional),
  status: Enum ['pending', 'in-progress', 'completed'] (default: 'pending'),
  priority: Enum ['low', 'medium', 'high'] (default: 'medium'),
  dueDate: Date (required),
  category: Enum ['Work', 'Personal', 'Shopping', 'Health', 'Other'] (required),
  createdAt: Date (auto-generated),
  updatedAt: Date (auto-generated)
}
```

## Error Handling

- **400**: Validation errors (missing required fields, invalid enum values, incorrect data types)
- **404**: Resource not found
- **500**: Server errors

## Example Usage

### Create a new task:
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project documentation",
    "description": "Write comprehensive documentation for the API",
    "dueDate": "2024-12-31T23:59:59.000Z",
    "category": "Work",
    "priority": "high"
  }'
```

### Get all tasks:
```bash
curl http://localhost:5000/api/tasks
```

### Update a task:
```bash
curl -X PUT http://localhost:5000/api/tasks/TASK_ID \
  -H "Content-Type: application/json" \
  -d '{"status": "in-progress"}'
```

### Delete a task:
```bash
curl -X DELETE http://localhost:5000/api/tasks/TASK_ID
```





