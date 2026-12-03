# Splitwise Selective Split Feature

## Split Among Specific People (Not Always Everyone!)

When adding or editing expenses in group chat, you can now **select exactly who participated** in the expense. No more forcing everyone to split lunch costs when only 3 people ate!

## How It Works

### 🍽️ Real-World Example
**Scenario:** Group of 5 friends - Alice, Bob, Charlie, Dave, Emma
- Alice, Bob, and Charlie went for lunch: ₹900
- Dave and Emma didn't go

**Old behavior:** ₹900 ÷ 5 = ₹180 each (unfair to Dave & Emma!)  
**New behavior:** ₹900 ÷ 3 = ₹300 each (only Alice, Bob, Charlie split it!)

## User Interface

### Adding an Expense
When you click **"Add Expense"** (💸), you get a beautiful modal with:

1. **Description** - What was the expense for?
2. **Amount** - How much in ₹?
3. **Paid By** - Who paid? (dropdown of all members)
4. **Category** - Food, Travel, Entertainment, etc.
5. **Split Among** - ✨ **SELECT SPECIFIC PEOPLE** ✨
   - Checkboxes for each group member
   - "Toggle All" button to quickly select/deselect everyone
   - By default, the person creating the expense is pre-selected

### Editing an Expense
When you click **"Edit"** on an expense:
- All fields are editable including **who it's split among**
- Current participants are pre-selected
- Change who was involved after the fact

## UI Features

### Visual Indicators
- **Checkboxes** - Easy to see who's selected
- **Pre-selection** - Creator is automatically included
- **Toggle All** - Quick way to include/exclude everyone
- **Member Names** - Clear labels for each person

### Expense Display
When viewing expenses in the list, you'll see:
```
🍽️ Lunch - ₹900
Paid by: Alice
Split among: Alice, Bob, Charlie (shown as chips/badges)
```

## Backend Support

The API already supported `split_among` parameter, now the frontend lets you control it!

### API Payload
```json
{
  "description": "Lunch",
  "amount": 900,
  "paid_by": "Alice",
  "category": "food",
  "split_type": "equal",
  "split_among": ["Alice", "Bob", "Charlie"]
}
```

### Validation
- ✅ At least 1 person must be selected
- ✅ All selected people must be group members
- ✅ Split is calculated only among selected people

## Balance Calculations

Balances are calculated correctly based on who was actually involved:

**Example:**
- Alice paid ₹900 for lunch with Bob and Charlie
- Each person's share: ₹300
- Alice's balance: +₹600 (she paid ₹900, owes ₹300)
- Bob's balance: -₹300 (owes Alice)
- Charlie's balance: -₹300 (owes Alice)
- **Dave & Emma's balance: ₹0** (not involved!)

## Chat Notifications

When an expense is added, the chat message indicates who it was split among:

**All members:**
```
💸 Alice added expense: Lunch - ₹900 (split equally)
```

**Specific members:**
```
💸 Alice added expense: Lunch - ₹900 (split among Alice, Bob, Charlie)
```

## Use Cases

### Perfect For:
- 🍕 **Meals** - Only those who ate split the bill
- 🎬 **Movie tickets** - Only those who went pay
- 🚕 **Shared rides** - Only passengers split the fare
- 🛒 **Groceries** - Only roommates who'll eat split it
- ⚽ **Activities** - Only participants pay

### Not For:
- 🏠 **Rent** - Usually everyone pays (but you can still select all)
- 💡 **Utilities** - Usually split equally among all roommates

## Mobile Friendly

The modal is fully responsive:
- Scrollable on small screens
- Touch-friendly checkboxes
- Clear buttons and labels
- Works great on phones and tablets

## Comparison to Old System

| Feature | Old (Prompts) | New (Modal) |
|---------|---------------|-------------|
| Select members | ❌ Always all | ✅ Choose specific |
| UI | Basic prompts | Beautiful modal |
| Validation | Manual | Built-in |
| Toggle all | ❌ No | ✅ Yes |
| Pre-selection | ❌ No | ✅ Yes |
| Mobile UX | ⚠️ OK | ✅ Great |
| Edit members | ❌ No | ✅ Yes |

## Benefits

1. 🎯 **Fairness** - Only those involved pay their share
2. 💡 **Flexibility** - Different expenses, different participants
3. 👥 **Clarity** - See exactly who was involved
4. ✏️ **Editable** - Fix mistakes later
5. 📱 **User-Friendly** - Beautiful, intuitive interface
6. ⚡ **Quick** - Toggle All for group expenses
7. 🧮 **Accurate** - Balances calculated correctly

## Technical Details

### Files Modified
- `templates/group_chat.html`
  - `addExpenseAdvanced()` - Now shows modal with member selection
  - `editExpense()` - Allows editing split_among
  - Helper functions: `toggleAllMembers()`, `submitExpense()`, etc.

### No Backend Changes
The backend API (`splitwise.py`) already supported `split_among` parameter, so only frontend changes were needed!

## Testing Checklist

**Add Expense:**
- [ ] Add expense with all members → splits equally
- [ ] Add expense with 2 of 5 members → only those 2 split it
- [ ] Try submitting with no members selected → should show error
- [ ] Use "Toggle All" button → should select/deselect all
- [ ] Check balances → only selected members affected

**Edit Expense:**
- [ ] Edit expense and add more people → recalculates splits
- [ ] Edit expense and remove people → recalculates splits
- [ ] Edit all fields (amount, category, members) → all update correctly

**Display:**
- [ ] Expense list shows "split among" chips/badges
- [ ] Chat message indicates who was involved
- [ ] Summary balances only show debt for involved members

## Future Enhancements

Potential improvements (not yet implemented):
- 🧮 **Unequal splits** - Different amounts for different people
- 💯 **Percentage splits** - 60/40 split instead of 50/50
- 📊 **Quick templates** - "Just me and X" buttons
- 💰 **Custom amounts** - Manually enter each person's share
- 🔍 **Search members** - For large groups

## Summary

You can now split expenses among specific people, not just everyone in the group. This makes Splitwise in group chat **fair, flexible, and accurate** for real-world scenarios where different people participate in different expenses!

🎉 **No more unfair splits!** 🎉
