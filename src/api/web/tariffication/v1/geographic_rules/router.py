from fastapi import APIRouter

from src.api.web.tariffication.v1.geographic_rules.create_geographic_rule.endpoint import (
    create_geographic_rule_router_v1,
)
from src.api.web.tariffication.v1.geographic_rules.create_geographic_rule_parent.endpoint import (
    create_geographic_rule_parents_router_v1,
)
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule.endpoint import get_geographic_rule_router_v1
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule_parents.endpoint import (
    get_geographic_rule_parents_router_v1,
)
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rules.endpoint import get_geographic_rules_router_v1
from src.api.web.tariffication.v1.geographic_rules.update_geographic_rule.endpoint import (
    update_geographic_rule_router_v1,
)
from src.api.web.tariffication.v1.geographic_rules.update_geographic_rule_parent.endpoint import (
    update_geographic_rule_parents_router_v1,
)


geographic_rules_router_v1 = APIRouter(prefix='/geographic-rules', tags=['geographic_rules'])

geographic_rules_router_v1.include_router(create_geographic_rule_router_v1)
geographic_rules_router_v1.include_router(create_geographic_rule_parents_router_v1)
geographic_rules_router_v1.include_router(get_geographic_rules_router_v1)
geographic_rules_router_v1.include_router(get_geographic_rule_parents_router_v1)
geographic_rules_router_v1.include_router(get_geographic_rule_router_v1)
geographic_rules_router_v1.include_router(update_geographic_rule_router_v1)
geographic_rules_router_v1.include_router(update_geographic_rule_parents_router_v1)
