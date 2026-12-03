# Splitwise Member Synchronization

## Bidirectional Automatic Sync Between Group Chat and Splitwise

When a Splitwise group is linked to a group chat via `chat_group_id`, members are **automatically synchronized in both directions**:

### ✅ Adding Members (Works Both Ways)

#### From Group Chat → Splitwise
When a new member is added to the group chat:
1. User is added to the group chat members
2. System checks if a Splitwise group is linked to this chat
3. If linked, the new member is **automatically added** to the Splitwise group
4. The new member can immediately see and participate in expenses

**Endpoint:** `POST /api/groups/<group_id>/members`

#### From Splitwise → Group Chat
When a member is added via `/splitwise` page:
1. User is added to the Splitwise group
2. System checks if the group has a `chat_group_id`
3. If linked, the new member is **automatically added** to the group chat
4. The new member can immediately see chat messages and expenses

**Endpoint:** `POST /api/sw/groups/<group_id>/members`

### ✅ Removing Members (Works Both Ways)

#### From Group Chat → Splitwise
When a member is removed from the group chat:
1. User is removed from the group chat members
2. System checks if a Splitwise group is linked to this chat
3. If linked, the member is **automatically removed** from the Splitwise group
   - **Exception:** The Splitwise group creator cannot be removed from the Splitwise group
4. Removed member loses access to group expenses

**Endpoint:** `DELETE /api/groups/<group_id>/members/<target>`

#### From Splitwise → Group Chat
When a member is removed via `/splitwise` page:
1. User is removed from the Splitwise group
2. System checks if the group has a `chat_group_id`
3. If linked, the member is **automatically removed** from the group chat
   - **Exception:** The group chat creator cannot be removed from the chat
4. Removed member loses access to chat messages

**Endpoint:** `DELETE /api/sw/groups/<group_id>/members/<member>`

## Technical Implementation

### Code Location
- **File:** `app.py` (chat → Splitwise sync)
  - Functions: `add_group_member()` and `remove_group_member()`
- **File:** `splitwise.py` (Splitwise → chat sync)
  - Functions: `add_member()` and `remove_member()`

### How It Works

#### Chat → Splitwise (app.py)
```python
# When adding a member to chat
sw_group = sw_groups_col.find_one({'chat_group_id': group_id})
if sw_group:
    sw_groups_col.update_one(
        {'chat_group_id': group_id}, 
        {'$addToSet': {'members': target}}
    )

# When removing a member from chat
sw_group = sw_groups_col.find_one({'chat_group_id': group_id})
if sw_group and sw_group.get('created_by') != target:
    sw_groups_col.update_one(
        {'chat_group_id': group_id}, 
        {'$pull': {'members': target}}
    )
```

#### Splitwise → Chat (splitwise.py)
```python
# When adding a member to Splitwise
chat_group_id = g.get('chat_group_id')
if chat_group_id:
    groups_col.update_one(
        {'group_id': chat_group_id}, 
        {'$addToSet': {'members': new_member}}
    )

# When removing a member from Splitwise
chat_group_id = g.get('chat_group_id')
if chat_group_id:
    chat_group = groups_col.find_one({'group_id': chat_group_id})
    if chat_group and chat_group.get('creator') != member:
        groups_col.update_one(
            {'group_id': chat_group_id}, 
            {'$pull': {'members': member}}
        )
```

## User Experience

### Scenario 1: Add Member from Chat
1. Admin adds "alice" to group chat "Weekend Trip"
2. Alice is **automatically** added to the Splitwise group
3. Alice receives notification: "💬 Admin added you to Weekend Trip"
4. Alice can see chat messages AND expenses immediately

### Scenario 2: Add Member from Splitwise Page
1. Admin adds "bob" via `/splitwise` page
2. Bob is **automatically** added to the group chat "Weekend Trip"
3. Bob receives notification: "👥 Added to a Split group"
4. Bob can see expenses AND chat messages immediately

### Scenario 3: Remove from Chat
1. Admin removes "charlie" from group chat
2. Charlie is **automatically** removed from Splitwise group
3. Charlie loses access to both chat and expenses

### Scenario 4: Remove from Splitwise Page
1. Admin removes "dave" via `/splitwise` page
2. Dave is **automatically** removed from group chat
3. Dave loses access to both expenses and chat

## Important Notes

1. **Creator Protection**:
   - Splitwise group creator cannot be removed from Splitwise
   - Group chat creator cannot be removed from chat
   
2. **Historical Data**: Past expenses and messages are preserved

3. **Balance Calculations**: Balances include removed members' debts

4. **Error Handling**: If sync fails, the primary operation still succeeds (graceful degradation)

5. **Notifications**:
   - Added to chat → notification with chat link
   - Added to Splitwise → notification with `/splitwise` link

## Benefits

- 🔄 **Bidirectional Sync**: Works from both chat and Splitwise pages
- 🎯 **Always in Sync**: No matter where you add/remove, both stay synchronized
- 👥 **Instant Access**: New members immediately see everything
- 🛡️ **One Source of Truth**: Zero data discrepancies
- 🧹 **Clean Removal**: Removed members lose all access
- 🤝 **Seamless UX**: Users don't need to know about the sync—it just works

## Testing Checklist

**Add from Chat:**
- [ ] Add member to group chat → verify they appear in Splitwise group
- [ ] New member can see expenses in chat modal
- [ ] New member can see expenses on `/splitwise` page

**Add from Splitwise:**
- [ ] Add member via `/splitwise` page → verify they appear in group chat
- [ ] New member can send chat messages
- [ ] New member can see expenses in both places

**Remove from Chat:**
- [ ] Remove member from chat → verify removed from Splitwise
- [ ] Removed member cannot access chat or expenses
- [ ] Try to remove Splitwise creator → verify they stay in Splitwise

**Remove from Splitwise:**
- [ ] Remove member via `/splitwise` → verify removed from chat
- [ ] Removed member cannot access Splitwise or chat
- [ ] Try to remove chat creator → verify they stay in chat

**Edge Cases:**
- [ ] Sync works when group has no chat link (no errors)
- [ ] Sync works when Splitwise has no group link (no errors)
- [ ] Error in sync doesn't break primary operation
