from roboflow import Roboflow

rf = Roboflow(api_key="Ggq5vxoWg4AGLQs23xm5")

print("✓ Connected to Roboflow")

# Print workspace
ws = rf.workspace()
print("\nYour Workspace:")
print(ws)

# Print projects
print("\nProjects in this Workspace:")
for p in ws.projects():
    print(f"- {p.name}   |   ID: {p.project_id}")
