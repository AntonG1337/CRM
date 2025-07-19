# Policy Tracker - Clean Component Extraction

This project contains surgically extracted, working components from an old insurance CRM project. All broken Supabase integrations, complex authentication logic, and error-prone components have been discarded.

## ✅ **EXTRACTED WORKING COMPONENTS**

### **High-Quality UI Components**
- **`ThemeComponents.tsx`** - Complete glassmorphic design system with TypeScript
  - GlassmorphicCard, MetricCard, StyledInput, StyledSelect, StyledButton
  - Theme safety helpers and color mapping
  - Responsive design with proper fallbacks

- **`StatusBadge.tsx`** - Clean status management component
  - Dynamic color coding for different statuses
  - Reusable status style functions

- **`CommissionPreview.tsx`** - Real-time commission calculation display
  - Live commission preview with validation
  - Beautiful glassmorphic UI with animations

### **Solid Business Logic**
- **`commissionCalculator.ts`** - Comprehensive commission calculation engine
  - Support for 19+ carriers with complex rules
  - Age modifiers and base adjustments
  - Dynamic filtering for carriers/products/risk classes

- **`commissionRules.ts`** - Well-structured commission rules system
  - 50+ commission rules for different carriers
  - Structured data for efficient lookups
  - Normalized key system

- **`theme.ts`** - Clean theme management
  - Dark glassmorphic theme system
  - Status color utilities
  - Component style definitions

### **Clean TypeScript Interfaces**
- **`types.ts`** - Well-structured TypeScript interfaces
  - Policy, FormData, DateFilter interfaces
  - ClientDetailsForm interface
  - Clean, maintainable type definitions

### **Working Pages**
- **`login.tsx`** - Clean authentication UI
  - Glassmorphic design with proper error handling
  - Demo login functionality
  - Toast notification system

- **`dashboard.tsx`** - Policy tracking dashboard
  - Metric cards with real-time data
  - Policy status overview
  - Recent activity feed

## ❌ **DISCARDED BROKEN COMPONENTS**

- **Supabase Integration** - Broken with mock data and complex auth
- **AddPolicyForm.tsx** - Overly complex with broken dependencies
- **PolicyTable.tsx** - Large file with broken data fetching
- **AuthContext.tsx** - Complex authentication with hardcoded admin logic
- **Most context files** - Broken Supabase dependencies

## 🚀 **Project Structure**

```
src/
├── components/
│   ├── types.ts                 # Clean TypeScript interfaces
│   ├── ThemeComponents.tsx      # Glassmorphic UI system
│   ├── StatusBadge.tsx          # Status management
│   └── CommissionPreview.tsx    # Commission display
├── pages/
│   ├── _app.tsx                 # App wrapper
│   ├── index.tsx                # Redirect to login
│   ├── login.tsx                # Authentication page
│   └── dashboard.tsx            # Main dashboard
├── utils/
│   ├── theme.ts                 # Theme management
│   ├── commissionCalculator.ts  # Commission logic
│   └── commissionRules.ts       # Commission rules
└── styles/
    └── globals.css              # Global styles + Tailwind
```

## 🎨 **Design System**

### **Glassmorphic Theme**
- Dark gradient backgrounds
- Semi-transparent cards with blur effects
- Consistent color palette
- Smooth animations and transitions

### **Color System**
- **Primary**: Blue (#3b82f6)
- **Success**: Green (#10b981)
- **Warning**: Yellow (#f59e0b)
- **Error**: Red (#ef4444)

### **Component Library**
- **GlassmorphicCard**: Main container component
- **MetricCard**: Data display with color coding
- **StyledInput/Select**: Form components
- **StyledButton**: Interactive elements
- **StatusBadge**: Status indicators

## 💰 **Commission System**

### **Supported Carriers (19+)**
- Liberty Bankers
- Mutual of Omaha
- American Amicable
- Corebridge
- AHL
- Baltimore Life
- Foresters
- GTL
- Royal Neighbors of America
- SBLI
- Transamerica
- United Home Life
- CICA
- F&G
- Columbus Life
- Ameritas
- Kansas City Life

### **Product Types**
- **FEX**: Final Expense
- **IUL**: Indexed Universal Life
- **UL**: Universal Life
- **Term**: Term Life

### **Features**
- Real-time commission calculation
- Age-based modifiers
- Risk class adjustments
- Dynamic product filtering

## 🛠 **Getting Started**

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Run Development Server**
   ```bash
   npm run dev
   ```

3. **Build for Production**
   ```bash
   npm run build
   ```

## 📋 **Available Scripts**

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

## 🎯 **Key Features**

### **Working Components**
- ✅ Clean, maintainable code
- ✅ Proper TypeScript interfaces
- ✅ Responsive design
- ✅ Glassmorphic UI
- ✅ Commission calculation engine
- ✅ Status management
- ✅ Theme system

### **Removed Complexity**
- ❌ Broken Supabase integration
- ❌ Complex authentication logic
- ❌ Overly complex forms
- ❌ Error-prone components
- ❌ Hardcoded admin logic

## 🔧 **Technology Stack**

- **Framework**: Next.js 14
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI**: Custom glassmorphic components
- **State**: React hooks
- **Routing**: Next.js router

## 📝 **Notes**

This extraction focused on **quality over quantity**. Only components that were:
- ✅ Properly typed with TypeScript
- ✅ Clean and maintainable
- ✅ Working without external dependencies
- ✅ Well-structured and documented

Were included in the final project. All broken, complex, or error-prone components were discarded to create a clean, working foundation for the policy tracker application. # CRM
# CRM
