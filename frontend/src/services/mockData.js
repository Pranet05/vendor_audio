import dayjs from 'dayjs'

export const mockUser = {
  id: 1,
  name: 'Rahul Kumar',
  language: 'Hindi',
  businessType: 'Fruit & Vegetable Seller',
  createdAt: '2024-01-15',
}

export const mockTodaySummary = {
  sales: 3840,
  expenses: 1250,
  profit: 2590,
  date: dayjs().format('YYYY-MM-DD'),
  recentEntries: [
    { id: 1, type: 'sale', description: '5 kg Potatoes sold', amount: 200, time: '14:32' },
    { id: 2, type: 'expense', description: 'Transport auto fare', amount: 150, time: '13:15' },
    { id: 3, type: 'sale', description: '2 kg Tomatoes sold', amount: 120, time: '12:48' },
    { id: 4, type: 'expense', description: 'Fresh Onions wholesale restocked', amount: 800, time: '11:30' },
    { id: 5, type: 'sale', description: '10 bunches Spinach sold', amount: 300, time: '10:15' },
  ],
  topItems: [
    { name: 'Potatoes (kg)', quantity: 45, revenue: 1800 },
    { name: 'Tomatoes (kg)', quantity: 32, revenue: 1920 },
    { name: 'Onions (kg)', quantity: 60, revenue: 2400 },
    { name: 'Spinach (bunch)', quantity: 20, revenue: 600 },
  ],
}

export const mockInventory = [
  { id: 1, name: 'Potatoes', stock: 15, unit: 'kg', minStock: 20, expiryDays: 14, status: 'low' },
  { id: 2, name: 'Tomatoes', stock: 8, unit: 'kg', minStock: 10, expiryDays: 5, status: 'low' },
  { id: 3, name: 'Coriander/Dhaniya', stock: 1, unit: 'kg', minStock: 3, expiryDays: 2, status: 'critical' },
  { id: 4, name: 'Onions', stock: 40, unit: 'kg', minStock: 15, expiryDays: 30, status: 'ok' },
  { id: 5, name: 'Carrots', stock: 12, unit: 'kg', minStock: 5, expiryDays: 10, status: 'ok' },
  { id: 6, name: 'Green Chillies', stock: 2, unit: 'kg', minStock: 3, expiryDays: 4, status: 'low' },
  { id: 7, name: 'Lemons', stock: 30, unit: 'pieces', minStock: 20, expiryDays: 5, status: 'ok' },
  { id: 8, name: 'Spinach', stock: 25, unit: 'bunches', minStock: 10, expiryDays: 2, status: 'ok' },
]

export const mockRestockSuggestions = [
  { itemId: 1, name: 'Potatoes', suggestedQty: '50 kg', reason: 'High demand expected tomorrow' },
  { itemId: 2, name: 'Tomatoes', suggestedQty: '20 kg', reason: 'Current stock low' },
  { itemId: 3, name: 'Coriander/Dhaniya', suggestedQty: '5 kg', reason: 'Expiring/low stock alert' },
  { itemId: 6, name: 'Green Chillies', suggestedQty: '3 kg', reason: 'Below minimum stock' },
]

export const mockInsightsMonthly = {
  totalSales: 98420,
  totalExpenses: 34560,
  totalProfit: 63860,
  dailyAverage: 3174,
  bestDay: { date: '2024-03-15', profit: 4820, label: 'Friday 15th' },
  topItems: [
    { name: 'Onions', revenue: 28400, quantity: 946 },
    { name: 'Potatoes', revenue: 22000, quantity: 1100 },
    { name: 'Tomatoes', revenue: 18600, quantity: 620 },
    { name: 'Cabbage', revenue: 14200, quantity: 473 },
    { name: 'Carrots', revenue: 8200, quantity: 205 },
  ],
  chartData: Array.from({ length: 28 }, (_, i) => ({
    day: i + 1,
    sales: Math.floor(2800 + Math.random() * 2400),
    expenses: Math.floor(900 + Math.random() * 700),
    profit: Math.floor(1600 + Math.random() * 1800),
  })),
  forecast: {
    nextWeekTrend: 'up',
    message: 'Expect 12% higher sales next week due to upcoming festival',
  },
}

export const mockLedger = {
  month: 3,
  year: 2024,
  totalSales: 98420,
  totalExpenses: 34560,
  netProfit: 63860,
  salesBreakdown: [
    { item: 'Onions', quantity: 946, unitPrice: 30, total: 28380 },
    { item: 'Potatoes', quantity: 1100, unitPrice: 20, total: 22000 },
    { item: 'Tomatoes', quantity: 620, unitPrice: 30, total: 18600 },
    { item: 'Cabbage', quantity: 473, unitPrice: 30, total: 14190 },
    { item: 'Carrots', quantity: 205, unitPrice: 40, total: 8200 },
  ],
  expenseBreakdown: [
    { category: 'Wholesale Vegetables', amount: 28400 },
    { category: 'Transportation (Auto)', amount: 3200 },
    { category: 'Polythene/Bags', amount: 1960 },
    { category: 'Cart Maintenance', amount: 1000 },
  ],
  monthlySummaries: [
    { month: 'Jan 2024', sales: 82000, expenses: 29000, profit: 53000 },
    { month: 'Feb 2024', sales: 88000, expenses: 31000, profit: 57000 },
    { month: 'Mar 2024', sales: 98420, expenses: 34560, profit: 63860 },
  ],
}

export const LANGUAGES = [
  'Hindi', 'Marathi', 'Tamil', 'Telugu', 'Kannada', 'Bengali',
  'Gujarati', 'Punjabi', 'Malayalam', 'Odia', 'English', 'Urdu',
]

export const BUSINESS_TYPES = [
  'Street Food Vendor', 'Chaat & Snacks', 'Fruit & Vegetable Seller',
  'Tea & Coffee Stall', 'Juice Corner', 'Saree & Clothing',
  'Mobile Accessories', 'Stationery', 'Flowers', 'Other',
]
