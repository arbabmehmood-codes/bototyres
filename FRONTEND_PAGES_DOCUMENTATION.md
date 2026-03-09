# Frontend Pages Structure & Color Scheme Documentation

## Overview
This document provides a comprehensive overview of all main frontend pages in the BotoTYRE Pakistan website, excluding the admin panel. Each page's structure, sections, and detailed color scheme are documented.

---

## Color Scheme (Global)

### Primary Colors
- **Primary Orange**: `#FFA500` (Orange) - Main brand color
- **Primary Orange Hover**: `#FF9F00` (Slightly darker orange)
- **Primary Orange Gradient**: `linear-gradient(135deg, #FFA500 0%, #FF9F00 100%)`

### Secondary Colors
- **Black**: `#000` - Text and borders
- **White**: `#fff` - Backgrounds
- **Gray Shades**:
  - Light Gray: `#f0f0f0`, `#f5f5f5`, `#f8f9fa`
  - Medium Gray: `#e2e8f0`, `#cbd5e1`
  - Dark Gray: `#333`, `#94a3b8`

### Accent Colors
- **WhatsApp Green**: `#25D366` (WhatsApp button)
- **WhatsApp Green Hover**: `#20BA5A`
- **Red**: Used for sale badges and notifications
- **Blue**: `#007bff` - Used in some notification banners
- **Green**: `#28a745` - Used in some notification banners

### Text Colors
- **Primary Text**: `#000` (Black)
- **Secondary Text**: `#333` (Dark Gray)
- **Muted Text**: `#94a3b8` (Light Gray)
- **White Text**: `#fff` (On colored backgrounds)

---

## Page Structure

### 1. Home Page (`/`)
**Template**: `home/templates/home/home.html`  
**CSS**: `home/static/home/css/home.css`

#### Structure:
1. **Notification Banner** (Top of page, before header)
   - Scrolling text banner
   - Configurable colors (red, blue, green, orange, purple, black, or custom)
   - Height: 5vh (minimum 40px)

2. **Hero Slider Section**
   - Full-width image slider with auto-rotation
   - Contains tyre search filter overlay
   - Slider dots navigation
   - Background images from admin panel

3. **Hot Sales Products Section**
   - Grid layout (2 rows × 4 columns = 8 products)
   - Product cards with:
     - Product image
     - Product name
     - Tyre size
     - Quantity selection (1, 2, 3, 4, 5+ tyres)
     - Price display
     - Add to cart button
     - Sale/Featured badges
   - Hover effects on cards

4. **Service Van Section**
   - Two-column layout (text + image slider)
   - Text content:
     - Heading: "We are the creators of Pakistan's first fully custom-built mobile service platform"
     - Description paragraphs
     - "Book Service Now" CTA button
   - Image slider showing service van images
   - Background: White

5. **Tyre Pattern Section**
   - Grid layout displaying tyre pattern images
   - Title: "Tyre Pattern of Our Tyres"
   - Multiple pattern images in grid format
   - Background: White

6. **Customer Reviews Section**
   - Grid layout showing customer review images
   - Title: "What our customers are saying"
   - Mix of regular (706×456px) and tall (706×1157px) review images
   - "View All Reviews" CTA button
   - Background: White

#### Color Scheme:
- **Background**: `#fff` (White)
- **Text**: `#000` (Black)
- **Primary Accent**: `#FFA500` (Orange) - Buttons, links, highlights
- **Notification Banner**: Gradient based on selected color
- **Product Cards**: White background with orange hover effects
- **Section Titles**: Black text with orange accents

---

### 2. Products/Shop Page (`/products/`)
**Template**: `products/templates/products/index.html`  
**CSS**: `products/static/products/css/products.css`

#### Structure:
1. **Hero Section**
   - Full-width banner
   - Title: "Ready to Roll? Get the Tyres Your Car Deserves"
   - Background: White with orange accents

2. **Main Content Layout** (Two-column)
   - **Left Sidebar**: Filters
     - Tyre Specifications (Width, Profile, Rim Size)
     - Tyre Type checkboxes (Run Flat, Eco-Friendly, Sport/Performance)
     - Special Offers (Featured, On Sale)
     - Price Range slider with min/max inputs
     - Clear Filters button
   - **Right Content**: Product Grid
     - Toolbar with:
       - Results count
       - Sort dropdown (Best Match, Price Low-High, Price High-Low, Rating, Popular)
       - Filter toggle button (mobile)
     - Product grid (responsive)
     - Each product card shows:
       - Product image
       - Product name
       - Rating stars
       - Feature icons (Fuel Efficiency, Wet Grip, Noise, Run Flat)
       - Tyre size
       - Quantity selection options
       - Price display
       - "Product Details" link
       - "Add to Cart" button
       - Sale/Featured badges
     - Pagination controls

3. **Tyre Selection Modal** (Overlay)
   - Product image
   - Product name and size
   - Quantity selection
   - Product details link
   - Add to cart button

#### Color Scheme:
- **Background**: `#fff` (White)
- **Primary Accent**: `#FFA500` (Orange) - Buttons, active filters, hover states
- **Filter Sidebar**: White background with light gray borders
- **Product Cards**: White background, orange hover effects
- **Badges**: 
  - Sale: Red background
  - Featured: Orange background
- **Buttons**: Orange background (`#FFA500`) with white text
- **Text**: `#000` (Black)

---

### 3. About Us Page (`/about/`)
**Template**: `about/templates/about/about.html`  
**CSS**: `about/static/about/css/about.css`

#### Structure:
1. **Hero Section**
   - Full-width background image with overlay
   - Title: "About The Tyre Experts"
   - Subtitle: "Excellence in Every Mile, Trust in Every Tire"
   - Decorative divider

2. **CEO's Message Section**
   - Two-column layout (text + image)
   - CEO title and description
   - CEO image (optional)
   - Background: White

3. **Our Team Section**
   - Grid layout of team member cards
   - Each card shows:
     - Team member image
     - Name overlay on hover
     - Position overlay on hover
   - Title: "Our Team"
   - Subtitle: "Meet the dedicated professionals behind The Tyre Experts"
   - Background: White

4. **Welfare Associations Section**
   - Grid layout of association cards
   - Each card shows:
     - Association image
     - Association name overlay on hover
   - Title: "Welfare Associations"
   - Subtitle: "Our commitment to giving back to the community"
   - Background: White

#### Color Scheme:
- **Hero Background**: Dark overlay on image
- **Hero Text**: White text
- **Section Backgrounds**: `#fff` (White)
- **Section Titles**: Black text with orange underlines
- **Card Hover Effects**: Orange overlays
- **Text**: `#000` (Black)

---

### 4. Services Page (`/services/`)
**Template**: `services/templates/services/index.html`  
**CSS**: `services/static/services/css/services.css`

#### Structure:
1. **Service Sections** (Repeated for each service)
   - Two-column layout (text + image slider)
   - **Left Column**: Text Content
     - Service title
     - Short description
     - Full description
   - **Right Column**: Image Slider
     - Multiple service images
     - Navigation arrows
     - Dot indicators
     - Auto-play functionality

2. **Book a Service Section** (Bottom)
   - Centered CTA section
   - Title: "Ready to Get Started?"
   - Description text
   - "Book a Service" button linking to contact page
   - Background: Orange gradient

#### Color Scheme:
- **Background**: `#fff` (White)
- **Service Sections**: Alternating layouts
- **CTA Section**: Orange gradient background (`#FFA500` to `#FF9F00`)
- **CTA Text**: White
- **Buttons**: Orange with white text
- **Slider Controls**: Orange accents

---

### 5. Customer Reviews Page (`/customer-reviews/`)
**Template**: `customer_reviews/templates/customer_reviews/index.html`  
**CSS**: `customer_reviews/static/customer_reviews/css/customer_reviews.css`

#### Structure:
1. **Hero Section**
   - Full-width banner
   - Title and description

2. **Reviews Grid**
   - Grid layout of review images
   - Mix of regular and tall images
   - Responsive grid

#### Color Scheme:
- **Background**: `#fff` (White)
- **Primary Accent**: `#FFA500` (Orange)
- **Text**: `#000` (Black)

---

### 6. News & Events Page (`/news-events/`)
**Template**: `news_events/templates/news_events/index.html`  
**CSS**: `news_events/static/news_events/css/news_events.css`

#### Structure:
1. **Hero Section**
   - Full-width banner
   - Title and description

2. **News/Events Grid**
   - Grid layout of news/event cards
   - Each card shows:
     - Event image
     - Event title
     - Event date
     - Event location
     - Description preview
     - "Read More" link

#### Color Scheme:
- **Background**: `#fff` (White)
- **Primary Accent**: `#FFA500` (Orange)
- **Card Backgrounds**: White with shadows
- **Text**: `#000` (Black)

---

### 7. Our History Page (`/our-history/`)
**Template**: `history/templates/history/index.html`  
**CSS**: `history/static/history/css/history.css`

#### Structure:
1. **Hero Section**
   - Full-width banner
   - Title: "Our History"

2. **Timeline Section**
   - Vertical timeline layout
   - Milestone cards showing:
     - Year
     - Title
     - Description
     - Image (optional)
     - Special milestone indicators

#### Color Scheme:
- **Background**: `#fff` (White)
- **Timeline Line**: Orange (`#FFA500`)
- **Milestone Cards**: White with orange accents
- **Special Milestones**: Highlighted with orange
- **Text**: `#000` (Black)

---

### 8. Contact Us Page (`/contact/`)
**Template**: `contactus/templates/contactus/index.html`  
**CSS**: `contactus/static/contactus/css/contactus.css`

#### Structure:
1. **Hero Section**
   - Full-width banner
   - Title and description

2. **Contact Form Section**
   - Contact form with fields:
     - Name
     - Email
     - Phone
     - Subject
     - Message
   - Submit button

3. **Contact Information Section**
   - Company address
   - Phone numbers
   - Email addresses
   - Business hours

#### Color Scheme:
- **Background**: `#fff` (White)
- **Form Inputs**: White background with gray borders
- **Input Focus**: Orange border (`#FFA500`)
- **Submit Button**: Orange background (`#FFA500`) with white text
- **Text**: `#000` (Black)

---

### 9. Dealers Location Page (`/dealers-location/`)
**Template**: `dealers/templates/dealers/index.html`  
**CSS**: `dealers/static/dealers/css/dealers.css`

#### Structure:
1. **Hero Section**
   - Full-width banner
   - Title and description

2. **Map Section**
   - Interactive Google Maps integration
   - Dealer location markers
   - Map controls

3. **Dealer List Section**
   - List of dealer locations
   - Location details
   - Map interaction buttons

#### Color Scheme:
- **Background**: `#fff` (White)
- **Map Markers**: Orange (`#FFA500`)
- **Buttons**: Orange with white text
- **Text**: `#000` (Black)

---

### 10. Careers Page (`/careers/`)
**Template**: `careers/templates/careers/index.html`  
**CSS**: `careers/static/careers/css/careers.css`

#### Structure:
1. **Hero Section**
   - Full-width banner
   - Title and description

2. **Job Listings Section**
   - Grid/list of job openings
   - Each job card shows:
     - Job title
     - Department
     - Location
     - Job type
     - Salary range
     - Description preview
     - "Apply Now" button

3. **Application Form Section**
   - Job application form
   - CV upload
   - Submit button

#### Color Scheme:
- **Background**: `#fff` (White)
- **Job Cards**: White with shadows
- **Apply Buttons**: Orange (`#FFA500`) with white text
- **Text**: `#000` (Black)

---

## Common Components

### Header (All Pages)
**Template**: `base/templates/base/header.html`  
**CSS**: `base/static/base/css/header.css`

#### Structure:
- **Logo**: Left side, clickable link to home
- **Navigation Menu**: Center
  - Home
  - Shop (Products)
  - About (dropdown: Our History, CEO Message)
  - Services
  - Customer Reviews
  - News & Events
  - Contact (dropdown: Dealers Location, Contact Us)
- **User Actions**: Right side
  - Cart icon (if authenticated)
  - Login/Logout buttons
  - User profile link (if authenticated)
- **Mobile Menu**: Hamburger icon for mobile devices

#### Color Scheme:
- **Background**: `#fff` (White)
- **Text**: `#000` (Black)
- **Hover States**: Orange background (`#FFA500`) with white text
- **Active Links**: Orange background
- **Border**: Light gray (`rgba(0,0,0,0.1)`)
- **Shadow**: `0 2px 5px rgba(0,0,0,0.1)`

---

### Footer (All Pages)
**Template**: `base/templates/base/footer.html`  
**CSS**: `base/static/base/css/footer.css`

#### Structure:
- **Company Information**: Logo, description
- **Quick Links**: Navigation links
- **Contact Information**: Address, phone, email
- **Social Media Links**: Icons for social platforms
- **Copyright**: Year and company name

#### Color Scheme:
- **Background**: `#fff` (White)
- **Text**: `#000` (Black)
- **Links**: Orange (`#FFA500`) on hover
- **Social Icons**: Orange fill on hover
- **Borders**: Light gray

---

### Cart Sidebar (Authenticated Users)
**Template**: `cart/templates/cart/cart_sidebar.html`  
**CSS**: `cart/static/cart/css/cart_sidebar.css`

#### Structure:
- **Slide-out sidebar** from right
- **Cart Items List**: Product cards with:
  - Product image
  - Product name
  - Quantity controls
  - Price
  - Remove button
- **Cart Summary**: Subtotal, total
- **Checkout Button**: Links to checkout page

#### Color Scheme:
- **Background**: `#fff` (White)
- **Primary Accent**: `#FFA500` (Orange)
- **Buttons**: Orange with white text
- **Text**: `#000` (Black)

---

### WhatsApp Floating Button (All Pages)
**CSS**: `base/static/base/css/base.css`

#### Structure:
- **Fixed position** bottom-right corner
- **WhatsApp icon** (Font Awesome)
- **Hover effect**: Scale up

#### Color Scheme:
- **Icon Color**: `#25D366` (WhatsApp Green)
- **Hover Color**: `#20BA5A` (Darker green)
- **Shadow**: `0 2px 8px rgba(0, 0, 0, 0.2)`

---

## Responsive Design

### Breakpoints:
- **Desktop**: 1200px and above
- **Tablet**: 768px - 1199px
- **Mobile**: Below 768px
- **Small Mobile**: Below 480px

### Mobile Adaptations:
- Navigation menu converts to hamburger menu
- Filter sidebar becomes overlay/modal
- Grid layouts become single column
- Font sizes adjust
- Touch-friendly button sizes
- Optimized image loading

---

## Typography

### Font Family:
- **Primary**: `'Arial', 'Helvetica', sans-serif`

### Font Sizes:
- **Hero Titles**: 3rem (48px)
- **Section Titles**: 2rem (32px)
- **Subheadings**: 1.5rem (24px)
- **Body Text**: 1rem (16px)
- **Small Text**: 0.875rem (14px)

### Font Weights:
- **Headings**: Bold (700)
- **Body**: Normal (400)
- **Links**: Medium (500)

---

## Interactive Elements

### Buttons:
- **Primary**: Orange background (`#FFA500`), white text, rounded corners
- **Hover**: Darker orange (`#FF9F00`)
- **Active**: Slightly darker
- **Disabled**: Gray background, reduced opacity

### Links:
- **Default**: Black text
- **Hover**: Orange color (`#FFA500`)
- **Active**: Orange background with white text

### Form Inputs:
- **Default**: White background, gray border (`#e2e8f0`)
- **Focus**: Orange border (`#FFA500`), orange shadow
- **Error**: Red border
- **Success**: Green border

### Cards:
- **Default**: White background, light shadow
- **Hover**: Elevated shadow, orange accents
- **Border**: Light gray (`#e2e8f0`)

---

## Animation & Transitions

### Common Animations:
- **Hover Transitions**: 0.2s - 0.3s ease
- **Button Hover**: Scale and color change
- **Card Hover**: Shadow elevation
- **Menu Toggle**: Slide animations
- **Slider Transitions**: Fade/slide effects

### Performance:
- CSS transforms for animations
- Will-change properties for optimized rendering
- Lazy loading for images
- Debounced scroll events

---

## Accessibility Features

- Semantic HTML5 elements
- ARIA labels on interactive elements
- Keyboard navigation support
- Focus indicators (orange outline)
- Alt text for images
- Proper heading hierarchy
- Color contrast compliance (WCAG AA)

---

## Browser Support

- **Modern Browsers**: Chrome, Firefox, Safari, Edge (latest 2 versions)
- **CSS Features**: Flexbox, Grid, CSS Variables
- **JavaScript**: ES6+ with fallbacks
- **Responsive**: Mobile-first approach

---

## Notes

1. All pages extend `base/base.html` template
2. Color scheme is consistent across all pages
3. Orange (`#FFA500`) is the primary brand color used throughout
4. White backgrounds with black text for readability
5. Orange accents for CTAs and interactive elements
6. Responsive design ensures mobile compatibility
7. All images are optimized and lazy-loaded
8. Forms include CSRF protection
9. Cart functionality requires authentication
10. WhatsApp button appears on all pages for quick contact

