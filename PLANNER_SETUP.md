# Microsoft Teams Planner Setup Guide

This guide will walk you through setting up Microsoft Teams Planner integration for the Meeting Transcript Agent.

## Prerequisites

- Microsoft 365 account with Teams access
- Azure AD admin access (or ability to register apps)
- A Teams plan already created in Microsoft Planner

## Step 1: Register an Azure AD Application

1. **Go to Azure Portal**
   - Navigate to https://portal.azure.com
   - Sign in with your Microsoft 365 account

2. **Register a New Application**
   - Go to **Azure Active Directory** → **App registrations**
   - Click **New registration**
   - Fill in the details:
     - **Name**: `Meeting Transcript Agent` (or your preferred name)
     - **Supported account types**: Select "Accounts in this organizational directory only"
     - **Redirect URI**: Leave blank for now
   - Click **Register**

3. **Note Your Application IDs**
   - After registration, you'll see the **Overview** page
   - Copy and save these values:
     - **Application (client) ID** → This is your `PLANNER_CLIENT_ID`
     - **Directory (tenant) ID** → This is your `PLANNER_TENANT_ID`

## Step 2: Create a Client Secret

1. **Generate Client Secret**
   - In your app registration, go to **Certificates & secrets**
   - Click **New client secret**
   - Add a description: `Meeting Transcript Agent Secret`
   - Choose an expiration period (recommended: 24 months)
   - Click **Add**

2. **Copy the Secret Value**
   - **IMPORTANT**: Copy the secret **Value** immediately (not the Secret ID)
   - This is your `PLANNER_CLIENT_SECRET`
   - You won't be able to see it again after leaving this page!

## Step 3: Configure API Permissions

1. **Add Required Permissions**
   - Go to **API permissions** in your app registration
   - Click **Add a permission**
   - Select **Microsoft Graph**
   - Choose **Application permissions** (not Delegated)

2. **Add These Permissions**:
   - `Tasks.ReadWrite.All` - Read and write all tasks
   - `Group.ReadWrite.All` - Read and write all groups (required for Planner)
   - `User.Read.All` - Read all users' basic profiles (for assigning tasks)

3. **Grant Admin Consent**
   - After adding permissions, click **Grant admin consent for [Your Organization]**
   - Click **Yes** to confirm
   - All permissions should now show a green checkmark under "Status"

## Step 4: Get Your Plan ID

### Method 1: Using Microsoft Graph Explorer (Recommended)

1. **Open Graph Explorer**
   - Go to https://developer.microsoft.com/en-us/graph/graph-explorer
   - Sign in with your Microsoft 365 account

2. **Get Your Plans**
   - Run this query: `GET https://graph.microsoft.com/v1.0/me/planner/plans`
   - Find your plan in the response
   - Copy the `id` field → This is your `PLANNER_PLAN_ID`

### Method 2: Using the Planner URL

1. **Open Your Plan in Teams**
   - Go to Microsoft Teams
   - Navigate to your Planner tab
   - Look at the URL in your browser

2. **Extract Plan ID**
   - The URL will look like: `https://tasks.office.com/[tenant]/Home/PlanViews/[plan-id]`
   - Copy the plan ID from the URL → This is your `PLANNER_PLAN_ID`

## Step 5: Get Bucket ID (Optional)

If you want to organize tasks into a specific bucket:

1. **Using Graph Explorer**
   - Run: `GET https://graph.microsoft.com/v1.0/planner/plans/{plan-id}/buckets`
   - Replace `{plan-id}` with your actual plan ID
   - Find your bucket in the response
   - Copy the `id` field → This is your `PLANNER_BUCKET_ID`

2. **Create a New Bucket** (if needed)
   - You can create buckets directly in Teams Planner
   - Or use Graph Explorer to create one via API

## Step 6: Configure Environment Variables

1. **Copy the Example File**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` File**
   ```env
   # Task Management System
   TASK_SYSTEM=planner
   
   # Microsoft Teams Planner Configuration
   PLANNER_TENANT_ID=your-tenant-id-here
   PLANNER_CLIENT_ID=your-client-id-here
   PLANNER_CLIENT_SECRET=your-client-secret-here
   PLANNER_PLAN_ID=your-plan-id-here
   PLANNER_BUCKET_ID=your-bucket-id-here  # Optional
   
   # LLM Configuration
   OPENAI_API_KEY=sk-your-openai-api-key-here
   LLM_PROVIDER=openai
   LLM_MODEL=gpt-4
   
   # Agent Configuration
   MAX_RETRIES=3
   STORY_POINT_SCALE=1,2,3,5,8,13,21
   LOG_LEVEL=INFO
   ```

## Step 7: Test the Connection

Run the connection test to verify everything is set up correctly:

```bash
python main.py dummy.txt --test-connection
```

You should see:
```
=== Connection Test Results ===
Planner: ✓ Connected
LLM:     ✓ Connected
```

## Troubleshooting

### Error: "Insufficient privileges to complete the operation"

**Solution**: Make sure you've granted admin consent for the API permissions in Step 3.

### Error: "Invalid client secret"

**Solution**: 
- The client secret may have expired
- Generate a new client secret in Azure Portal
- Update your `.env` file with the new secret

### Error: "Resource not found for the segment 'plans'"

**Solution**: 
- Verify your `PLANNER_PLAN_ID` is correct
- Make sure the plan exists and you have access to it
- Try getting the plan ID again using Graph Explorer

### Error: "Access token validation failure"

**Solution**:
- Check that your `PLANNER_TENANT_ID` and `PLANNER_CLIENT_ID` are correct
- Ensure the app registration is in the correct Azure AD tenant

### Tasks Not Appearing in Planner

**Solution**:
- Check the bucket ID if you specified one
- Verify the plan ID is correct
- Look in the "Unassigned" bucket if no bucket ID was specified

## Security Best Practices

1. **Protect Your Secrets**
   - Never commit `.env` file to version control
   - Store secrets securely (use Azure Key Vault in production)
   - Rotate client secrets regularly

2. **Principle of Least Privilege**
   - Only grant necessary permissions
   - Use separate app registrations for dev/prod environments

3. **Monitor Usage**
   - Review app activity in Azure AD logs
   - Set up alerts for unusual activity

## Additional Resources

- [Microsoft Graph API Documentation](https://docs.microsoft.com/en-us/graph/)
- [Planner API Reference](https://docs.microsoft.com/en-us/graph/api/resources/planner-overview)
- [Azure AD App Registration Guide](https://docs.microsoft.com/en-us/azure/active-directory/develop/quickstart-register-app)
- [Graph Explorer](https://developer.microsoft.com/en-us/graph/graph-explorer)

## Getting Help

If you encounter issues:

1. Check the logs (set `LOG_LEVEL=DEBUG` in `.env`)
2. Verify all credentials are correct
3. Test API access using Graph Explorer
4. Review Azure AD app permissions

---

**Next Steps**: Once configured, you can start processing meeting transcripts and creating tasks in Teams Planner! See [README.md](README.md) for usage instructions.