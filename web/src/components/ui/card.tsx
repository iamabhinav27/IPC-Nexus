import type {ComponentProps} from "react"
import {cn} from "@/lib/utils"
export function Card({className,...props}:ComponentProps<"div">){return <div className={cn("rounded-md border border-neutral-800 bg-neutral-950",className)} {...props}/>}
export function CardContent({className,...props}:ComponentProps<"div">){return <div className={cn("p-5",className)} {...props}/>}
