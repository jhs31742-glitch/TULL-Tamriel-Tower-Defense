#pragma once
#include "NifFile.hpp"
#include <map>
#include <set>
#include <functional>
#include <stdexcept>
inline void auditTree(nifly::NifFile& f){
 std::map<unsigned,unsigned> incoming;auto& h=f.GetHeader();
 for(auto* n:f.GetNodes())for(auto& child:n->childRefs){unsigned id=child.index;if(id==nifly::NIF_NPOS)continue;if(++incoming[id]!=1)throw std::runtime_error("duplicate scene parent block="+std::to_string(id));}
 if(incoming[f.GetBlockID(f.GetRootNode())])throw std::runtime_error("root has parent");
 for(auto* n:f.GetNodes())if(n!=f.GetRootNode()&&incoming[f.GetBlockID(n)]!=1)throw std::runtime_error("orphan node");
 for(auto* s:f.GetShapes())if(incoming[f.GetBlockID(s)]!=1)throw std::runtime_error("orphan shape");
 std::set<unsigned> visited;std::function<void(nifly::NiNode*)> walk=[&](nifly::NiNode* n){unsigned id=f.GetBlockID(n);if(!visited.insert(id).second)throw std::runtime_error("scene cycle");for(auto& c:n->childRefs)if(auto* child=h.GetBlock<nifly::NiNode>(c))walk(child);};walk(f.GetRootNode());if(visited.size()!=f.GetNodes().size())throw std::runtime_error("disconnected scene");
}
