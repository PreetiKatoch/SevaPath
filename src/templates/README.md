# Donor-Facing Web UI

This directory contains the HTML templates for the donor-facing web interface of the NGO Donation Platform.

## Pages

### Public Pages
- **index.html** - Landing page with platform overview and features
- **register.html** - Donor registration form
- **login.html** - Login page
- **search.html** - NGO search and discovery with filters

### Authenticated Pages
- **dashboard.html** - Donor dashboard with donation summary and history
- **donate.html** - Donation flow for one-time and recurring donations
- **recurring.html** - Manage recurring donations
- **receipts.html** - View and download tax receipts
- **privacy.html** - Privacy settings and dispute reporting

## Features

### Responsive Design
All pages are mobile-responsive and work on devices of all sizes.

### Authentication
Pages automatically detect authentication status and show/hide appropriate UI elements.

### API Integration
All pages integrate with the backend API through the JavaScript API client (`/static/js/api.js`).

### User Experience
- Loading states for async operations
- Success/error alerts
- Form validation
- Modal dialogs
- Intuitive navigation

## Usage

### Starting the Server
```bash
python -m src.main
```

### Accessing the UI
Open your browser to:
- Home: http://localhost:8000/
- Register: http://localhost:8000/register
- Login: http://localhost:8000/login
- Search: http://localhost:8000/search
- Dashboard: http://localhost:8000/dashboard (requires login)

## Development

### File Structure
```
src/
├── static/
│   ├── css/
│   │   └── main.css          # Main stylesheet
│   └── js/
│       ├── api.js            # API client
│       └── app.js            # Application logic
└── templates/
    ├── index.html            # Landing page
    ├── register.html         # Registration
    ├── login.html            # Login
    ├── search.html           # NGO search
    ├── dashboard.html        # Dashboard
    ├── donate.html           # Donation flow
    ├── recurring.html        # Recurring donations
    ├── receipts.html         # Receipts
    └── privacy.html          # Privacy settings
```

### Customization

#### Styling
Edit `src/static/css/main.css` to customize colors, fonts, and layout.

CSS variables are defined at the top of the file:
```css
:root {
    --primary-color: #2563eb;
    --success-color: #10b981;
    /* ... */
}
```

#### API Endpoints
Update `API_BASE_URL` in `src/static/js/api.js` for production deployment.

#### Adding New Pages
1. Create HTML file in `src/templates/`
2. Add route in `src/main.py`:
```python
@app.get("/new-page", include_in_schema=False)
async def serve_new_page():
    return FileResponse(os.path.join(templates_dir, "new-page.html"))
```

## Browser Support
- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Security
- JWT tokens stored in localStorage
- HTTPS recommended for production
- CORS configured in FastAPI
- Input validation on all forms

## Accessibility
- Semantic HTML
- Form labels
- Keyboard navigation
- Screen reader friendly

## Performance
- Minimal JavaScript dependencies
- Optimized CSS
- Lazy loading where appropriate
- Efficient API calls

## Testing
Run the test script to verify all files are in place:
```bash
python test_donor_ui.py
```

## Production Deployment

### Checklist
- [ ] Update API_BASE_URL in api.js
- [ ] Minify CSS and JavaScript
- [ ] Enable gzip compression
- [ ] Configure CDN for static assets
- [ ] Set up SSL/TLS
- [ ] Test on multiple devices
- [ ] Configure caching headers
- [ ] Add security headers

### Recommended Optimizations
1. Use a CDN for static assets
2. Enable browser caching
3. Compress images
4. Minify HTML/CSS/JS
5. Use HTTP/2
6. Implement service workers for offline support

## Troubleshooting

### Pages not loading
- Check that FastAPI server is running
- Verify static files directory exists
- Check browser console for errors

### API calls failing
- Verify backend is running
- Check CORS configuration
- Verify API endpoints are correct
- Check authentication token

### Styling issues
- Clear browser cache
- Check CSS file is loading
- Verify CSS path in HTML

## Support
For issues or questions, refer to the main project documentation or contact the development team.
