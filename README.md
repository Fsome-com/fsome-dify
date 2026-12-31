# FSOME for Dify

Find and look up business contacts and companies, and follow funding rounds, leadership changes and acquisitions, inside your Dify apps.

**Author:** fsome · **Type:** tool · **Source:** https://github.com/Fsome-com/fsome-dify

## Set up

1. Sign in at https://fsome.com. There is a 7-day free trial with 1,000 contacts.
2. Create an API key with the `read` and `enrich` scopes.
3. In Dify, open the plugin, choose **Authorize** and paste the key. Dify checks it with a free request.

The plugin needs a connection to `https://fsome.com` and nothing else.

## Tools

| Tool | What it does | FSOME credits |
|---|---|---|
| Search contacts | Contacts by job title, level, department, country, company or size | 1 per record |
| Enrich contact | One person by work email, LinkedIn profile, or name and company domain | 1 when found |
| Search companies | Companies by name, keyword, country, industry, size, revenue or recent funding | 1 per record |
| Get signals | Recent funding rounds, leadership changes or acquisitions | 1 per record |

A search needs at least one filter and returns 10 records unless you ask for another number, up to 100. For the next page, pass `next_cursor` back as **Next page**.

## Example

Ask an agent with these tools: "Find five sales directors in Germany at companies with 51 to 200 employees." It calls **Search contacts** with `levels: director`, `departments: Sales`, `countries: Germany`, `employees_min: 51`, `employees_max: 200` and `limit: 5`.

## Privacy

See [PRIVACY.md](PRIVACY.md). Use the contact details in line with the privacy and marketing laws that apply to you.

## Help

Write to support@fsome.com or open an issue. The API reference is at https://fsome.com/api-docs.
