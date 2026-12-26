#pragma once
namespace tttd::developer {
inline bool available(bool compiled,bool configured){return compiled&&configured;}
inline bool mayExecute(bool compiled,bool configured,bool visible){return available(compiled,configured)&&visible;}
}
