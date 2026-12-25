package main
import("context";"time";"os";"fmt";"github.com/zixin947/ajk/internal/scan";"github.com/zixin947/ajk/internal/safety";"github.com/zixin947/ajk/internal/clean";"github.com/zixin947/ajk/internal/appdir";_ "github.com/zixin947/ajk/plugins/all")
func main(){
 h,_:=os.UserHomeDir();paths,_:=appdir.Resolve();cfg,_:=paths.ReadConfig()
 r:=scan.RunWithDiscovery(h,cfg,[]string{os.Args[1]},false)
 for _,b:=range r.Branches{
 if b.Name!="claude/old"||b.Protected!=""||b.Repo!=os.Args[1]{continue}
 p:=clean.Plan{Branches:[]scan.Branch{b},Items:[]clean.Choice{{Selected:true,Item:scan.Item{Kind:"branch",DeleteMode:scan.BranchDelete,Path:b.Repo,Project:scan.Project{Root:b.Repo},Branch:b.Name,Head:b.Head,ID:b.ID}}}}
 p.RunID="qa-branch";p.Time=time.Now();p.Total()
 fmt.Println(p.Execute(context.Background(),paths,safety.Policy{Home:h,Roots:r.Roots},os.Stdout,nil));return
 }
 panic("no branch")
}
