#include "tree_audit.hpp"
#include <filesystem>
#include <iostream>
int wmain(int argc,wchar_t** argv){try{nifly::NifFile f;if(argc!=2||f.Load(std::filesystem::path(argv[1])))return 2;auditTree(f);std::cout<<"TREE_PASS\n";return 0;}catch(const std::exception& e){std::cout<<"TREE_FAIL "<<e.what()<<'\n';return 1;}}
