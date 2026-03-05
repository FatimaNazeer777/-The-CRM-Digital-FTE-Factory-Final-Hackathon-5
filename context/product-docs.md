# FlowSync Product Documentation

## Table of Contents
1. Getting Started
2. Core Features
3. Automations
4. Integrations
5. Admin & Settings
6. Troubleshooting
7. API Reference

---

## 1. Getting Started

### Creating Your Workspace
1. Sign up at flowsync.io with your work email
2. Verify your email address
3. Create your workspace name (e.g., "acme-team")
4. Invite team members via email or shareable link

### Onboarding Checklist
- Complete profile setup
- Create your first project
- Invite at least 2 team members
- Try a pre-built template
- Set up one automation

### Keyboard Shortcuts
- `Ctrl/Cmd + K` - Quick command palette
- `Ctrl/Cmd + N` - New task
- `Ctrl/Cmd + /` - Show all shortcuts
- `G then H` - Go to Home
- `G then P` - Go to Projects

---

## 2. Core Features

### Projects
Projects are containers for your tasks and workflows.

**Creating a Project:**
1. Click "+ New Project" from the sidebar
2. Choose a template or start blank
3. Set project name, description, and visibility
4. Invite collaborators

**Project Views:**
- **Kanban**: Drag-and-drop cards across columns
- **Gantt**: Timeline view with dependencies
- **List**: Spreadsheet-like task list
- **Calendar**: Date-based task visualization

### Tasks
Tasks are individual work items within projects.

**Task Properties:**
- Title and description (supports markdown)
- Assignee(s) - multiple people can be assigned
- Due date and time
- Priority (Low, Medium, High, Urgent)
- Status (customizable per project)
- Tags/Labels
- Attachments (up to 50MB per file)
- Comments and mentions

**Recurring Tasks:**
Set tasks to repeat daily, weekly, monthly, or custom intervals.

### Collaboration
- **@mentions**: Tag team members in comments or descriptions
- **Activity Feed**: See all changes in real-time
- **Notifications**: Email, in-app, or push notifications
- **Guest Access**: Invite external collaborators with limited permissions

---

## 3. Automations

FlowSync Automate lets you build no-code workflows.

### Triggers
- Task created
- Task updated
- Status changed
- Due date approaching
- Assignee changed
- Comment added
- Custom field changed

### Actions
- Assign task
- Change status
- Add comment
- Send notification
- Create subtask
- Update due date
- Move to different project
- Send webhook

### Example Automations
1. **Auto-assign based on tag**: When tag "bug" is added, assign to Engineering lead
2. **Status progression**: When all subtasks complete, move parent to "Ready for Review"
3. **Overdue alerts**: When task is overdue, notify assignee and manager
4. **Client onboarding**: When deal marked "Won" in Salesforce, create onboarding project

### Automation Limits
| Plan | Automations | Runs/Month |
|------|-------------|------------|
| Starter | 5 | 1,000 |
| Professional | 25 | 10,000 |
| Enterprise | Unlimited | Unlimited |

---

## 4. Integrations

### Native Integrations

**Communication:**
- Slack - Receive notifications, create tasks from messages
- Microsoft Teams - Similar to Slack integration
- Email - Create tasks from emails, send updates

**File Storage:**
- Google Drive - Attach files, embed docs
- Dropbox - Same as Drive
- OneDrive - Microsoft integration

**CRM:**
- Salesforce - Sync contacts, create projects from opportunities
- HubSpot - Similar CRM sync

**Development:**
- GitHub - Link commits to tasks, auto-update status
- GitLab - Same as GitHub
- Jira - Two-way sync for engineering teams

**Calendar:**
- Google Calendar - Two-way sync with due dates
- Outlook Calendar - Microsoft calendar sync

### Connecting Integrations
1. Go to Settings > Integrations
2. Find the desired integration
3. Click "Connect"
4. Authenticate with the third-party service
5. Configure sync settings

### Webhooks
All plans support outgoing webhooks. Enterprise supports incoming webhooks for custom integrations.

**Webhook Events:**
- task.created
- task.updated
- task.deleted
- project.created
- comment.added
- status.changed

---

## 5. Admin & Settings

### User Management
- Invite/remove team members
- Set roles (Admin, Member, Guest, Viewer)
- View activity logs
- Manage groups/teams

### Roles & Permissions

| Permission | Admin | Member | Guest | Viewer |
|------------|-------|--------|-------|--------|
| Create projects | ✓ | ✓ | ✗ | ✗ |
| Delete projects | ✓ | ✗ | ✗ | ✗ |
| Invite members | ✓ | ✗ | ✗ | ✗ |
| Access automations | ✓ | ✓ | ✗ | ✗ |
| Manage integrations | ✓ | ✗ | ✗ | ✗ |
| View billing | ✓ | ✗ | ✗ | ✗ |

### Security Settings
- Two-factor authentication (2FA)
- Session management
- IP allowlisting (Enterprise)
- SSO/SAML (Enterprise)
- Audit logs (Professional+)

### Billing
- View current plan and usage
- Update payment method
- Download invoices
- Upgrade/downgrade plan
- Cancel subscription

---

## 6. Troubleshooting

### Common Issues

**Can't log in:**
- Reset password via "Forgot Password" link
- Check if email is verified
- Clear browser cache
- Try incognito mode

**Slow performance:**
- Check internet connection
- Reduce number of open projects
- Clear browser cache
- Try desktop app instead

**Notifications not working:**
- Check notification settings in profile
- Verify email isn't bouncing
- Check spam folder
- For push: ensure browser permissions granted

**Integrations failing:**
- Re-authenticate the integration
- Check if third-party service is up
- Verify you have admin access
- Review integration logs

**Automation not triggering:**
- Check if automation is enabled
- Verify trigger conditions match
- Check automation run limits
- Review automation logs

### Known Limitations
- Maximum 10,000 tasks per project
- Maximum 100 subtasks per task
- File attachments limited to 50MB each
- API rate limit: 1000 requests/minute

---

## 7. API Reference

### Authentication
All API requests require a Bearer token in the Authorization header.

```
Authorization: Bearer YOUR_API_KEY
```

Generate API keys in Settings > Developer > API Keys.

### Base URL
```
https://api.flowsync.io/v1
```

### Key Endpoints

**Projects:**
- `GET /projects` - List all projects
- `POST /projects` - Create project
- `GET /projects/{id}` - Get project details
- `PUT /projects/{id}` - Update project
- `DELETE /projects/{id}` - Delete project

**Tasks:**
- `GET /projects/{id}/tasks` - List tasks
- `POST /tasks` - Create task
- `GET /tasks/{id}` - Get task details
- `PUT /tasks/{id}` - Update task
- `DELETE /tasks/{id}` - Delete task

**Users:**
- `GET /users` - List workspace users
- `GET /users/me` - Get current user
- `PUT /users/me` - Update profile

### Rate Limits
- Starter: 100 requests/minute
- Professional: 500 requests/minute
- Enterprise: 1000 requests/minute

### Error Codes
| Code | Meaning |
|------|---------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Invalid API key |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |
