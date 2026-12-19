

from dataclasses import dataclass

import yaml
from pathlib import Path
@dataclass
class SkillAsset:
    name:str
    description:str
    root_path:Path

class SkillRegistry:
    def __init__(self,skills_root:Path):
        self.skills:dict[str, SkillAsset] = {}
        self._discover_skills(skills_root)


    def _discover_skills(self, skills_path:Path):
        """
        Discover skills in the given root path and populate the skills dictionary.
        """
        for skill_file in skills_path.glob('*/SKILL.md'):
            # Read the file 
            raw=skill_file.read_text(encoding='utf-8')
            _,fortmattext, body = raw.split('---',maxsplit=2)
          
            print(fortmattext)
            # Read the yaml file
            skill_data = yaml.safe_load(fortmattext)
            skill_name = skill_data.get('name')
            skill_description = skill_data.get('description')
            skill_parent_path = skill_file.parent.resolve()
            self.skills[skill_name] = SkillAsset(
                name=skill_name,
                description=skill_description,
                root_path=skill_parent_path
            )

    def build_indexes(self):
        """
        Build indexes for the skills.
        """
        lists=["Available skills (call `load_skill` only when a task matches):"]
        for skills in self.skills.values():
            lists.append(f"- {skills.name}: {skills.description}")
        return "\n".join(lists)
    
    @property
    def names(self)->list[str]:
        return list(self.skills.keys())

    # Read the skill file content
    def load_body(self, skill_name:Path) -> str:
        # Read the skill name from the regitry
        skill_asset=self.skills.get(skill_name)
        if skill_asset is None:
            raise ValueError(f"Skill '{skill_name}' not found in the registry.")
        raw=(skill_asset.root_path/"SKILL.md").read_text(encoding='utf-8')
        _,_,body = raw.split('---',maxsplit=2)
        # Find the other resources in the skill folder
        resources=[
            str(resource.relative_to(skill_asset.root_path))
            for resource in (skill_asset.root_path).rglob('*')
            if resource.is_file() and resource.name != "SKILL.md"
        ]

        return f"{body.strip()}\n\nAvailable files: {resources}"


    # Read the resources for a skill
    def get_skill_resources(self, skill_name:str,relative_path:str) -> str:
        skill_asset=self.skills.get(skill_name)
        if skill_asset is None:
            raise ValueError(f"Skill '{skill_name}' not found in the registry.")
        target_path=(skill_asset.root_path/relative_path).resolve()
        if not target_path.exists():
            raise ValueError(f"Resource '{relative_path}' not found in skill '{skill_name}'.")
        if not target_path.is_relative_to(skill_asset.root_path):
            raise ValueError(f"Resource '{relative_path}' is outside the skill '{skill_name}' directory.")
        # Read the file 
        raw=target_path.read_text(encoding='utf-8')
        return raw
        
        
        
